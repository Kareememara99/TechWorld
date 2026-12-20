/* TechWorld Wishlist + Compare persistence migration. Safe to run more than once. */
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
PRINT 'Wishlist and Compare database table is ready.';
