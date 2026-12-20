/* =========================================================
   TechWorld E-Commerce Database
   ========================================================= */

IF DB_ID(N'TechWorldDB') IS NULL
    CREATE DATABASE TechWorldDB;
GO

USE TechWorldDB;
GO

/* 1. Users and customer address */
CREATE TABLE dbo.[User] (
    UserID          INT IDENTITY(1,1) PRIMARY KEY,
    FullName        NVARCHAR(150) NOT NULL,
    Email           NVARCHAR(254) NOT NULL,
    PasswordHash    NVARCHAR(255) NOT NULL,
    Phone           NVARCHAR(30) NULL,
    [Role]          NVARCHAR(20) NOT NULL
        CONSTRAINT DF_User_Role DEFAULT ('Customer'),
    IsActive        BIT NOT NULL CONSTRAINT DF_User_IsActive DEFAULT (1),
    CreatedAt       DATETIME2(0) NOT NULL CONSTRAINT DF_User_CreatedAt DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT UQ_User_Email UNIQUE (Email),
    CONSTRAINT CK_User_Role CHECK ([Role] IN ('Admin','Customer'))
);
GO

CREATE TABLE dbo.CustomerAddress (
    AddressID       INT IDENTITY(1,1) PRIMARY KEY,
    UserID          INT NOT NULL,
    Governorate     NVARCHAR(100) NOT NULL,
    City            NVARCHAR(100) NOT NULL,
    Street          NVARCHAR(200) NOT NULL,
    Building        NVARCHAR(50) NULL,
    Apartment       NVARCHAR(50) NULL,
    PostalCode      NVARCHAR(20) NULL,
    AdditionalInfo  NVARCHAR(500) NULL,
    UpdatedAt       DATETIME2(0) NOT NULL CONSTRAINT DF_CustomerAddress_UpdatedAt DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT FK_CustomerAddress_User FOREIGN KEY (UserID) REFERENCES dbo.[User](UserID),
    CONSTRAINT UQ_CustomerAddress_User UNIQUE (UserID)
);
GO

/* Shipping fees are configurable by the admin */
CREATE TABLE dbo.ShippingZone (
    ShippingZoneID  INT IDENTITY(1,1) PRIMARY KEY,
    Governorate     NVARCHAR(100) NOT NULL,
    City            NVARCHAR(100) NOT NULL,
    ShippingFee     DECIMAL(10,2) NOT NULL,
    IsActive        BIT NOT NULL CONSTRAINT DF_ShippingZone_IsActive DEFAULT (1),
    CONSTRAINT CK_ShippingZone_Fee CHECK (ShippingFee >= 0),
    CONSTRAINT UQ_ShippingZone_Location UNIQUE (Governorate, City)
);
GO

/* 2. Product catalog */
CREATE TABLE dbo.Category (
    CategoryID      INT IDENTITY(1,1) PRIMARY KEY,
    CategoryName    NVARCHAR(100) NOT NULL,
    [Description]   NVARCHAR(500) NULL,
    IsActive        BIT NOT NULL CONSTRAINT DF_Category_IsActive DEFAULT (1),
    CONSTRAINT UQ_Category_Name UNIQUE (CategoryName)
);
GO

CREATE TABLE dbo.Brand (
    BrandID         INT IDENTITY(1,1) PRIMARY KEY,
    BrandName       NVARCHAR(100) NOT NULL,
    IsActive        BIT NOT NULL CONSTRAINT DF_Brand_IsActive DEFAULT (1),
    CONSTRAINT UQ_Brand_Name UNIQUE (BrandName)
);
GO

CREATE TABLE dbo.Product (
    ProductID       INT IDENTITY(1,1) PRIMARY KEY,
    CategoryID      INT NOT NULL,
    BrandID         INT NOT NULL,
    ProductName     NVARCHAR(200) NOT NULL,
    [Description]   NVARCHAR(MAX) NULL,
    IsActive        BIT NOT NULL CONSTRAINT DF_Product_IsActive DEFAULT (1),
    CreatedAt       DATETIME2(0) NOT NULL CONSTRAINT DF_Product_CreatedAt DEFAULT (SYSUTCDATETIME()),
    UpdatedAt       DATETIME2(0) NOT NULL CONSTRAINT DF_Product_UpdatedAt DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT FK_Product_Category FOREIGN KEY (CategoryID) REFERENCES dbo.Category(CategoryID),
    CONSTRAINT FK_Product_Brand FOREIGN KEY (BrandID) REFERENCES dbo.Brand(BrandID)
);
GO

CREATE TABLE dbo.ProductSpecification (
    SpecificationID INT IDENTITY(1,1) PRIMARY KEY,
    ProductID       INT NOT NULL,
    SpecificationName NVARCHAR(100) NOT NULL,
    SpecificationValue NVARCHAR(500) NOT NULL,
    DisplayOrder    INT NOT NULL CONSTRAINT DF_ProductSpecification_Order DEFAULT (0),
    CONSTRAINT FK_ProductSpecification_Product FOREIGN KEY (ProductID) REFERENCES dbo.Product(ProductID) ON DELETE CASCADE,
    CONSTRAINT CK_ProductSpecification_Order CHECK (DisplayOrder >= 0),
    CONSTRAINT UQ_ProductSpecification UNIQUE (ProductID, SpecificationName)
);
GO

CREATE TABLE dbo.ProductVariant (
    VariantID       INT IDENTITY(1,1) PRIMARY KEY,
    ProductID       INT NOT NULL,
    SKU             NVARCHAR(80) NOT NULL,
    Color           NVARCHAR(80) NULL,
    Storage         NVARCHAR(80) NULL,
    RAM             NVARCHAR(80) NULL,
    Size            NVARCHAR(80) NULL,
    [Price]         DECIMAL(12,2) NOT NULL,
    StockQuantity   INT NOT NULL CONSTRAINT DF_ProductVariant_Stock DEFAULT (0),
    IsActive        BIT NOT NULL CONSTRAINT DF_ProductVariant_IsActive DEFAULT (1),
    CreatedAt       DATETIME2(0) NOT NULL CONSTRAINT DF_ProductVariant_CreatedAt DEFAULT (SYSUTCDATETIME()),
    UpdatedAt       DATETIME2(0) NOT NULL CONSTRAINT DF_ProductVariant_UpdatedAt DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT FK_ProductVariant_Product FOREIGN KEY (ProductID) REFERENCES dbo.Product(ProductID),
    CONSTRAINT UQ_ProductVariant_SKU UNIQUE (SKU),
    CONSTRAINT CK_ProductVariant_Price CHECK ([Price] > 0),
    CONSTRAINT CK_ProductVariant_Stock CHECK (StockQuantity >= 0)
);
GO

CREATE TABLE dbo.ProductImage (
    ImageID         INT IDENTITY(1,1) PRIMARY KEY,
    ProductID       INT NOT NULL,
    VariantID       INT NULL,
    ImageURL        NVARCHAR(1000) NOT NULL,
    AltText         NVARCHAR(250) NULL,
    IsPrimary       BIT NOT NULL CONSTRAINT DF_ProductImage_IsPrimary DEFAULT (0),
    DisplayOrder    INT NOT NULL CONSTRAINT DF_ProductImage_Order DEFAULT (0),
    CONSTRAINT FK_ProductImage_Product FOREIGN KEY (ProductID) REFERENCES dbo.Product(ProductID) ON DELETE CASCADE,
    CONSTRAINT FK_ProductImage_Variant FOREIGN KEY (VariantID) REFERENCES dbo.ProductVariant(VariantID),
    CONSTRAINT CK_ProductImage_Order CHECK (DisplayOrder >= 0)
);
GO

/* 3. Carts */
CREATE TABLE dbo.Cart (
    CartID          INT IDENTITY(1,1) PRIMARY KEY,
    UserID          INT NULL,
    SessionToken    NVARCHAR(200) NULL,
    CartStatus      NVARCHAR(20) NOT NULL CONSTRAINT DF_Cart_Status DEFAULT ('Active'),
    CreatedAt       DATETIME2(0) NOT NULL CONSTRAINT DF_Cart_CreatedAt DEFAULT (SYSUTCDATETIME()),
    UpdatedAt       DATETIME2(0) NOT NULL CONSTRAINT DF_Cart_UpdatedAt DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT FK_Cart_User FOREIGN KEY (UserID) REFERENCES dbo.[User](UserID),
    CONSTRAINT CK_Cart_Owner CHECK (UserID IS NOT NULL OR SessionToken IS NOT NULL),
    CONSTRAINT CK_Cart_Status CHECK (CartStatus IN ('Active','Converted','Abandoned'))
);
GO

CREATE TABLE dbo.CartItem (
    CartItemID      INT IDENTITY(1,1) PRIMARY KEY,
    CartID          INT NOT NULL,
    VariantID       INT NOT NULL,
    Quantity        INT NOT NULL,
    AddedAt         DATETIME2(0) NOT NULL CONSTRAINT DF_CartItem_AddedAt DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT FK_CartItem_Cart FOREIGN KEY (CartID) REFERENCES dbo.Cart(CartID) ON DELETE CASCADE,
    CONSTRAINT FK_CartItem_Variant FOREIGN KEY (VariantID) REFERENCES dbo.ProductVariant(VariantID),
    CONSTRAINT CK_CartItem_Quantity CHECK (Quantity > 0),
    CONSTRAINT UQ_CartItem_Variant UNIQUE (CartID, VariantID)
);
GO

/* 4. Orders, payments and delivery */
CREATE TABLE dbo.Orders (
    OrderID             INT IDENTITY(1,1) PRIMARY KEY,
    UserID              INT NOT NULL,
    ShippingZoneID      INT NULL,
    OrderNumber         NVARCHAR(30) NOT NULL,
    OrderStatus         NVARCHAR(30) NOT NULL CONSTRAINT DF_Orders_Status DEFAULT ('Pending'),
    Subtotal            DECIMAL(12,2) NOT NULL,
    DiscountAmount      DECIMAL(12,2) NOT NULL CONSTRAINT DF_Orders_Discount DEFAULT (0),
    ShippingFee         DECIMAL(10,2) NOT NULL,
    TotalAmount         DECIMAL(12,2) NOT NULL,
    ShippingName        NVARCHAR(150) NOT NULL,
    ShippingPhone       NVARCHAR(30) NOT NULL,
    ShippingGovernorate NVARCHAR(100) NOT NULL,
    ShippingCity        NVARCHAR(100) NOT NULL,
    ShippingStreet      NVARCHAR(200) NOT NULL,
    ShippingBuilding    NVARCHAR(50) NULL,
    ShippingApartment   NVARCHAR(50) NULL,
    ShippingPostalCode  NVARCHAR(20) NULL,
    ShippingAdditionalInfo NVARCHAR(500) NULL,
    CustomerNotes       NVARCHAR(1000) NULL,
    CreatedAt           DATETIME2(0) NOT NULL CONSTRAINT DF_Orders_CreatedAt DEFAULT (SYSUTCDATETIME()),
    UpdatedAt           DATETIME2(0) NOT NULL CONSTRAINT DF_Orders_UpdatedAt DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT FK_Orders_User FOREIGN KEY (UserID) REFERENCES dbo.[User](UserID),
    CONSTRAINT FK_Orders_ShippingZone FOREIGN KEY (ShippingZoneID) REFERENCES dbo.ShippingZone(ShippingZoneID),
    CONSTRAINT UQ_Orders_OrderNumber UNIQUE (OrderNumber),
    CONSTRAINT CK_Orders_Amounts CHECK (
        Subtotal >= 0 AND DiscountAmount >= 0 AND ShippingFee >= 0
        AND TotalAmount >= 0 AND DiscountAmount <= Subtotal
    ),
    CONSTRAINT CK_Orders_Status CHECK (OrderStatus IN
        ('Pending','Confirmed','Processing','Shipped','Delivered','Cancelled','Return Requested','Returned'))
);
GO

CREATE TABLE dbo.OrderItem (
    OrderItemID         INT IDENTITY(1,1) PRIMARY KEY,
    OrderID             INT NOT NULL,
    VariantID           INT NULL,
    ProductNameSnapshot NVARCHAR(200) NOT NULL,
    VariantSnapshot     NVARCHAR(300) NULL,
    SKUSnapshot         NVARCHAR(80) NULL,
    UnitPrice           DECIMAL(12,2) NOT NULL,
    Quantity            INT NOT NULL,
    LineTotal           DECIMAL(12,2) NOT NULL,
    CONSTRAINT FK_OrderItem_Order FOREIGN KEY (OrderID) REFERENCES dbo.Orders(OrderID) ON DELETE CASCADE,
    CONSTRAINT FK_OrderItem_Variant FOREIGN KEY (VariantID) REFERENCES dbo.ProductVariant(VariantID),
    CONSTRAINT CK_OrderItem_UnitPrice CHECK (UnitPrice >= 0),
    CONSTRAINT CK_OrderItem_Quantity CHECK (Quantity > 0),
    CONSTRAINT CK_OrderItem_LineTotal CHECK (LineTotal >= 0)
);
GO

CREATE TABLE dbo.Payment (
    PaymentID           INT IDENTITY(1,1) PRIMARY KEY,
    OrderID             INT NOT NULL,
    PaymentMethod       NVARCHAR(20) NOT NULL,
    PaymentStatus       NVARCHAR(20) NOT NULL CONSTRAINT DF_Payment_Status DEFAULT ('Pending'),
    Amount              DECIMAL(12,2) NOT NULL,
    TransactionReference NVARCHAR(100) NULL,
    FailureReason       NVARCHAR(500) NULL,
    PaidAt              DATETIME2(0) NULL,
    CreatedAt           DATETIME2(0) NOT NULL CONSTRAINT DF_Payment_CreatedAt DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT FK_Payment_Order FOREIGN KEY (OrderID) REFERENCES dbo.Orders(OrderID),
    CONSTRAINT CK_Payment_Method CHECK (PaymentMethod IN ('COD','Card')),
    CONSTRAINT CK_Payment_Status CHECK (PaymentStatus IN ('Pending','Successful','Failed','Refunded')),
    CONSTRAINT CK_Payment_Amount CHECK (Amount >= 0)
);
GO

CREATE TABLE dbo.Shipment (
    ShipmentID      INT IDENTITY(1,1) PRIMARY KEY,
    OrderID         INT NOT NULL,
    TrackingNumber  NVARCHAR(80) NULL,
    ShipmentStatus  NVARCHAR(30) NOT NULL CONSTRAINT DF_Shipment_Status DEFAULT ('Preparing'),
    ShippedAt       DATETIME2(0) NULL,
    DeliveredAt     DATETIME2(0) NULL,
    CONSTRAINT FK_Shipment_Order FOREIGN KEY (OrderID) REFERENCES dbo.Orders(OrderID),
    CONSTRAINT UQ_Shipment_Order UNIQUE (OrderID),
    CONSTRAINT UQ_Shipment_TrackingNumber UNIQUE (TrackingNumber),
    CONSTRAINT CK_Shipment_Status CHECK (ShipmentStatus IN ('Preparing','Shipped','In Transit','Out for Delivery','Delivered','Failed','Returned'))
);
GO

CREATE TABLE dbo.ShipmentTracking (
    TrackingID      INT IDENTITY(1,1) PRIMARY KEY,
    ShipmentID      INT NOT NULL,
    TrackingStatus  NVARCHAR(40) NOT NULL,
    [Location]      NVARCHAR(150) NULL,
    [Description]   NVARCHAR(500) NULL,
    UpdatedAt       DATETIME2(0) NOT NULL CONSTRAINT DF_ShipmentTracking_UpdatedAt DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT FK_ShipmentTracking_Shipment FOREIGN KEY (ShipmentID) REFERENCES dbo.Shipment(ShipmentID) ON DELETE CASCADE
);
GO

/* 5. Promotions */
CREATE TABLE dbo.PromoCode (
    PromoCodeID         INT IDENTITY(1,1) PRIMARY KEY,
    Code                NVARCHAR(50) NOT NULL,
    DiscountType        NVARCHAR(20) NOT NULL,
    DiscountValue       DECIMAL(12,2) NOT NULL,
    MinimumOrderAmount  DECIMAL(12,2) NOT NULL CONSTRAINT DF_Promo_Minimum DEFAULT (0),
    MaximumDiscount     DECIMAL(12,2) NULL,
    TotalUsageLimit     INT NULL,
    PerCustomerLimit    INT NOT NULL CONSTRAINT DF_Promo_PerCustomer DEFAULT (1),
    StartDate           DATETIME2(0) NOT NULL,
    EndDate             DATETIME2(0) NOT NULL,
    IsActive            BIT NOT NULL CONSTRAINT DF_Promo_IsActive DEFAULT (1),
    CONSTRAINT UQ_PromoCode_Code UNIQUE (Code),
    CONSTRAINT CK_Promo_DiscountType CHECK (DiscountType IN ('Percentage','Fixed')),
    CONSTRAINT CK_Promo_DiscountValue CHECK (DiscountValue > 0),
    CONSTRAINT CK_Promo_Minimum CHECK (MinimumOrderAmount >= 0),
    CONSTRAINT CK_Promo_MaxDiscount CHECK (MaximumDiscount IS NULL OR MaximumDiscount > 0),
    CONSTRAINT CK_Promo_UsageLimits CHECK ((TotalUsageLimit IS NULL OR TotalUsageLimit > 0) AND PerCustomerLimit > 0),
    CONSTRAINT CK_Promo_Dates CHECK (EndDate > StartDate),
    CONSTRAINT CK_Promo_Percentage CHECK (DiscountType <> 'Percentage' OR DiscountValue <= 100)
);
GO

CREATE TABLE dbo.PromoCodeUsage (
    UsageID             INT IDENTITY(1,1) PRIMARY KEY,
    PromoCodeID         INT NOT NULL,
    UserID              INT NOT NULL,
    OrderID             INT NOT NULL,
    DiscountApplied     DECIMAL(12,2) NOT NULL,
    UsedAt              DATETIME2(0) NOT NULL CONSTRAINT DF_PromoUsage_UsedAt DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT FK_PromoUsage_Promo FOREIGN KEY (PromoCodeID) REFERENCES dbo.PromoCode(PromoCodeID),
    CONSTRAINT FK_PromoUsage_User FOREIGN KEY (UserID) REFERENCES dbo.[User](UserID),
    CONSTRAINT FK_PromoUsage_Order FOREIGN KEY (OrderID) REFERENCES dbo.Orders(OrderID),
    CONSTRAINT UQ_PromoUsage_Order UNIQUE (OrderID),
    CONSTRAINT CK_PromoUsage_Discount CHECK (DiscountApplied >= 0)
);
GO

/* 6. Restock notification subscriptions */
CREATE TABLE dbo.RestockNotification (
    NotificationID INT IDENTITY(1,1) PRIMARY KEY,
    VariantID      INT NOT NULL,
    UserID         INT NULL,
    Email          NVARCHAR(254) NOT NULL,
    NotificationStatus NVARCHAR(20) NOT NULL CONSTRAINT DF_Restock_Status DEFAULT ('Pending'),
    CreatedAt      DATETIME2(0) NOT NULL CONSTRAINT DF_Restock_CreatedAt DEFAULT (SYSUTCDATETIME()),
    SentAt         DATETIME2(0) NULL,
    CONSTRAINT FK_Restock_Variant FOREIGN KEY (VariantID) REFERENCES dbo.ProductVariant(VariantID),
    CONSTRAINT FK_Restock_User FOREIGN KEY (UserID) REFERENCES dbo.[User](UserID),
    CONSTRAINT CK_Restock_Status CHECK (NotificationStatus IN ('Pending','Sent','Cancelled'))
);
GO

CREATE UNIQUE INDEX UX_Restock_Pending_Variant_Email
ON dbo.RestockNotification(VariantID, Email)
WHERE NotificationStatus = 'Pending';
GO

/* 7. Inventory audit trail */
CREATE TABLE dbo.InventoryTransaction (
    InventoryTransactionID BIGINT IDENTITY(1,1) PRIMARY KEY,
    VariantID       INT NOT NULL,
    AdminUserID     INT NULL,
    OrderItemID     INT NULL,
    TransactionType NVARCHAR(30) NOT NULL,
    QuantityChange  INT NOT NULL,
    PreviousQuantity INT NOT NULL,
    NewQuantity     INT NOT NULL,
    Notes           NVARCHAR(500) NULL,
    CreatedAt       DATETIME2(0) NOT NULL CONSTRAINT DF_InventoryTransaction_CreatedAt DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT FK_InventoryTransaction_Variant FOREIGN KEY (VariantID) REFERENCES dbo.ProductVariant(VariantID),
    CONSTRAINT FK_InventoryTransaction_Admin FOREIGN KEY (AdminUserID) REFERENCES dbo.[User](UserID),
    CONSTRAINT FK_InventoryTransaction_OrderItem FOREIGN KEY (OrderItemID) REFERENCES dbo.OrderItem(OrderItemID),
    CONSTRAINT CK_InventoryTransaction_Type CHECK (TransactionType IN ('StockIn','Sale','Return','Adjustment','Cancellation')),
    CONSTRAINT CK_InventoryTransaction_Quantities CHECK (
        PreviousQuantity >= 0 AND NewQuantity >= 0
        AND NewQuantity = PreviousQuantity + QuantityChange
    )
);
GO

/* 8. Returns */
CREATE TABLE dbo.ReturnRequest (
    ReturnRequestID INT IDENTITY(1,1) PRIMARY KEY,
    OrderID         INT NOT NULL,
    UserID          INT NOT NULL,
    Reason          NVARCHAR(1000) NOT NULL,
    ReturnStatus    NVARCHAR(30) NOT NULL CONSTRAINT DF_Return_Status DEFAULT ('Pending'),
    AdminNotes      NVARCHAR(1000) NULL,
    RequestedAt     DATETIME2(0) NOT NULL CONSTRAINT DF_Return_RequestedAt DEFAULT (SYSUTCDATETIME()),
    ReviewedAt      DATETIME2(0) NULL,
    ReceivedAt      DATETIME2(0) NULL,
    CONSTRAINT FK_Return_Order FOREIGN KEY (OrderID) REFERENCES dbo.Orders(OrderID),
    CONSTRAINT FK_Return_User FOREIGN KEY (UserID) REFERENCES dbo.[User](UserID),
    CONSTRAINT CK_Return_Status CHECK (ReturnStatus IN ('Pending','Approved','Rejected','Awaiting Item','Received','Inspected','Refunded','Completed'))
);
GO

CREATE TABLE dbo.ReturnItem (
    ReturnItemID    INT IDENTITY(1,1) PRIMARY KEY,
    ReturnRequestID INT NOT NULL,
    OrderItemID     INT NOT NULL,
    Quantity        INT NOT NULL,
    InspectionStatus NVARCHAR(30) NULL,
    RestockApproved BIT NOT NULL CONSTRAINT DF_ReturnItem_Restock DEFAULT (0),
    CONSTRAINT FK_ReturnItem_Request FOREIGN KEY (ReturnRequestID) REFERENCES dbo.ReturnRequest(ReturnRequestID) ON DELETE CASCADE,
    CONSTRAINT FK_ReturnItem_OrderItem FOREIGN KEY (OrderItemID) REFERENCES dbo.OrderItem(OrderItemID),
    CONSTRAINT UQ_ReturnItem_Request_OrderItem UNIQUE (ReturnRequestID, OrderItemID),
    CONSTRAINT CK_ReturnItem_Quantity CHECK (Quantity > 0),
    CONSTRAINT CK_ReturnItem_Inspection CHECK (InspectionStatus IS NULL OR InspectionStatus IN ('Pending','Accepted','Rejected','Damaged'))
);
GO

/* 9. Verified product reviews */
CREATE TABLE dbo.ProductReview (
    ReviewID        INT IDENTITY(1,1) PRIMARY KEY,
    UserID          INT NOT NULL,
    OrderItemID     INT NOT NULL,
    ProductID       INT NOT NULL,
    Rating          TINYINT NOT NULL,
    Comment         NVARCHAR(2000) NULL,
    IsVisible       BIT NOT NULL CONSTRAINT DF_ProductReview_IsVisible DEFAULT (1),
    CreatedAt       DATETIME2(0) NOT NULL CONSTRAINT DF_ProductReview_CreatedAt DEFAULT (SYSUTCDATETIME()),
    UpdatedAt       DATETIME2(0) NOT NULL CONSTRAINT DF_ProductReview_UpdatedAt DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT FK_ProductReview_User FOREIGN KEY (UserID) REFERENCES dbo.[User](UserID),
    CONSTRAINT FK_ProductReview_OrderItem FOREIGN KEY (OrderItemID) REFERENCES dbo.OrderItem(OrderItemID),
    CONSTRAINT FK_ProductReview_Product FOREIGN KEY (ProductID) REFERENCES dbo.Product(ProductID),
    CONSTRAINT UQ_ProductReview_OrderItem UNIQUE (OrderItemID),
    CONSTRAINT CK_ProductReview_Rating CHECK (Rating BETWEEN 1 AND 5)
);
GO

/* 10. Useful indexes */
CREATE INDEX IX_Product_Category ON dbo.Product(CategoryID);
CREATE INDEX IX_Product_Brand ON dbo.Product(BrandID);
CREATE INDEX IX_ProductVariant_Product ON dbo.ProductVariant(ProductID);
CREATE INDEX IX_ProductVariant_Stock ON dbo.ProductVariant(StockQuantity);
CREATE INDEX IX_ProductImage_Product ON dbo.ProductImage(ProductID, DisplayOrder);
CREATE INDEX IX_Cart_User_Status ON dbo.Cart(UserID, CartStatus);
CREATE INDEX IX_Orders_User_CreatedAt ON dbo.Orders(UserID, CreatedAt DESC);
CREATE INDEX IX_Orders_Status ON dbo.Orders(OrderStatus);
CREATE INDEX IX_OrderItem_Order ON dbo.OrderItem(OrderID);
CREATE INDEX IX_Payment_Order ON dbo.Payment(OrderID);
CREATE INDEX IX_ShipmentTracking_Shipment_Date ON dbo.ShipmentTracking(ShipmentID, UpdatedAt DESC);
CREATE INDEX IX_Restock_Variant_Status ON dbo.RestockNotification(VariantID, NotificationStatus);
CREATE INDEX IX_InventoryTransaction_Variant_Date ON dbo.InventoryTransaction(VariantID, CreatedAt DESC);
CREATE INDEX IX_ProductReview_Product_Visible ON dbo.ProductReview(ProductID, IsVisible);
GO

/* End of initial schema.
   Business workflows (checkout, stock updates, refunds, email dispatch,
   and review eligibility) must be implemented transactionally in Flask
   services / stored procedures, not by trusting browser input. */
