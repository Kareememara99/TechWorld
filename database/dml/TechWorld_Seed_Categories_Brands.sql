USE TechWorldDB;
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;

BEGIN TRY
    BEGIN TRANSACTION;

    /* 1. Categories */
    DECLARE @Categories TABLE
    (
        CategoryName NVARCHAR(100) NOT NULL,
        [Description] NVARCHAR(500) NOT NULL
    );

    INSERT INTO @Categories (CategoryName, [Description])
    VALUES
    (N'Smartphones', N'Smartphones from leading brands.'),
    (N'Laptops', N'Laptops for work, study, gaming and everyday use.'),
    (N'Tablets', N'Tablets for productivity, entertainment and study.'),
    (N'Earbuds & Headphones', N'Wireless earbuds, headphones and audio accessories.'),
    (N'Smartwatches', N'Smartwatches and wearable technology.'),
    (N'Chargers & Power Banks', N'Chargers, cables and portable power banks.'),
    (N'Gaming Accessories', N'Gaming peripherals and accessories.'),
    (N'Monitors', N'Monitors for work, entertainment and gaming.'),
    (N'Storage Devices', N'SSDs, USB drives, memory cards and storage accessories.'),
    (N'Networking', N'Routers, mesh systems and networking equipment.');

    INSERT INTO dbo.Category (CategoryName, [Description])
    SELECT c.CategoryName, c.[Description]
    FROM @Categories AS c
    WHERE NOT EXISTS
    (
        SELECT 1
        FROM dbo.Category AS existing
        WHERE existing.CategoryName = c.CategoryName
    );

    /* 2. Brands */
    DECLARE @Brands TABLE (BrandName NVARCHAR(100) NOT NULL);

    INSERT INTO @Brands (BrandName)
    VALUES
    (N'Samsung'),
    (N'Apple'),
    (N'Xiaomi'),
    (N'Redmi'),
    (N'HONOR'),
    (N'OPPO'),
    (N'realme'),
    (N'TECNO'),
    (N'ASUS'),
    (N'Lenovo'),
    (N'HP'),
    (N'Dell'),
    (N'Acer'),
    (N'JBL'),
    (N'Sony'),
    (N'Anker'),
    (N'Huawei'),
    (N'Amazfit'),
    (N'UGREEN'),
    (N'Baseus'),
    (N'Logitech'),
    (N'Razer'),
    (N'HyperX'),
    (N'SteelSeries'),
    (N'Microsoft'),
    (N'LG'),
    (N'MSI'),
    (N'SanDisk'),
    (N'Kingston'),
    (N'Western Digital'),
    (N'Crucial'),
    (N'TP-Link'),
    (N'D-Link');

    INSERT INTO dbo.Brand (BrandName)
    SELECT b.BrandName
    FROM @Brands AS b
    WHERE NOT EXISTS
    (
        SELECT 1
        FROM dbo.Brand AS existing
        WHERE existing.BrandName = b.BrandName
    );

    COMMIT TRANSACTION;

    PRINT 'Categories and brands seed data inserted successfully.';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;

    THROW;
END CATCH;
GO

/* Verify inserted data */
SELECT CategoryID, CategoryName, IsActive
FROM dbo.Category
ORDER BY CategoryID;

SELECT BrandID, BrandName, IsActive
FROM dbo.Brand
ORDER BY BrandID;
GO
