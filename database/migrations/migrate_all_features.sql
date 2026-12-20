/* Run this once in SSMS against TechWorldDB. Both sections are idempotent. */
USE TechWorldDB;
GO
IF OBJECT_ID(N'dbo.UserProductCollection', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.UserProductCollection
    (
        UserID INT NOT NULL,
        ProductID INT NOT NULL,
        CollectionType NVARCHAR(20) NOT NULL,
        CreatedAt DATETIME2(0) NOT NULL CONSTRAINT DF_UserProductCollection_CreatedAt DEFAULT SYSDATETIME(),
        CONSTRAINT PK_UserProductCollection PRIMARY KEY (UserID, ProductID, CollectionType),
        CONSTRAINT CK_UserProductCollection_Type CHECK (CollectionType IN (N'Wishlist', N'Compare')),
        CONSTRAINT FK_UserProductCollection_User FOREIGN KEY (UserID) REFERENCES dbo.[User](UserID) ON DELETE CASCADE,
        CONSTRAINT FK_UserProductCollection_Product FOREIGN KEY (ProductID) REFERENCES dbo.Product(ProductID) ON DELETE CASCADE
    );
    CREATE INDEX IX_UserProductCollection_User_Type ON dbo.UserProductCollection(UserID, CollectionType, CreatedAt);
END;
GO
IF COL_LENGTH('dbo.Shipment', 'EstimatedDeliveryDate') IS NULL
    ALTER TABLE dbo.Shipment ADD EstimatedDeliveryDate DATE NULL;
GO
/* SQL Server UNIQUE constraints allow only one NULL. A store needs many
   shipments without a tracking number until the courier assigns one. */
IF EXISTS (SELECT 1 FROM sys.key_constraints WHERE name='UQ_Shipment_TrackingNumber' AND parent_object_id=OBJECT_ID('dbo.Shipment'))
    ALTER TABLE dbo.Shipment DROP CONSTRAINT UQ_Shipment_TrackingNumber;
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='UX_Shipment_TrackingNumber_NotNull' AND object_id=OBJECT_ID('dbo.Shipment'))
    CREATE UNIQUE INDEX UX_Shipment_TrackingNumber_NotNull ON dbo.Shipment(TrackingNumber) WHERE TrackingNumber IS NOT NULL;
GO
IF EXISTS (SELECT 1 FROM sys.check_constraints WHERE name='CK_Shipment_Status' AND parent_object_id=OBJECT_ID('dbo.Shipment'))
    ALTER TABLE dbo.Shipment DROP CONSTRAINT CK_Shipment_Status;
GO
ALTER TABLE dbo.Shipment WITH CHECK ADD CONSTRAINT CK_Shipment_Status CHECK (ShipmentStatus IN ('Preparing','Shipped','In Transit','Out for Delivery','Delivered','Failed','Returned','Cancelled'));
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name='IX_Shipment_Status' AND object_id=OBJECT_ID('dbo.Shipment'))
    CREATE INDEX IX_Shipment_Status ON dbo.Shipment(ShipmentStatus);
GO
PRINT 'All TechWorld feature migrations completed.';
GO


/* Promo campaign seed: NEW10 gives 10% off eligible orders. Safe to rerun. */
IF OBJECT_ID('dbo.PromoCode','U') IS NOT NULL
BEGIN
    IF NOT EXISTS (SELECT 1 FROM dbo.PromoCode WHERE UPPER(Code)='NEW10')
    BEGIN
        INSERT INTO dbo.PromoCode (Code,DiscountType,DiscountValue,MinimumOrderAmount,MaximumDiscount,TotalUsageLimit,PerCustomerLimit,StartDate,EndDate,IsActive)
        VALUES ('NEW10','Percentage',10,0,NULL,NULL,1,SYSDATETIME(),DATEADD(YEAR,5,SYSDATETIME()),1);
    END
END
GO
