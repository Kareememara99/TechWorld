/*
    TechWorld - Smartphone Product Images (Batch 1)
    Database: TechWorldDB

    This script inserts only product images whose direct image URLs were
    identified from official manufacturer product pages.
    It is safe to re-run: existing ProductID + ImageURL pairs are not duplicated.

    Notes:
    - These are product-level images (VariantID = NULL), not per-colour images.
    - The URLs are hosted by the manufacturers/CDNs; hotlink availability can change.
    - No guessed image URLs are inserted for unverified models.
*/
USE TechWorldDB;
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;

BEGIN TRY
    BEGIN TRANSACTION;

    DECLARE @ImageSeed TABLE
    (
        BrandName   NVARCHAR(100)  NOT NULL,
        ProductName NVARCHAR(200)  NOT NULL,
        ImageURL    NVARCHAR(1000) NOT NULL,
        AltText     NVARCHAR(250)  NOT NULL,
        SourcePage  NVARCHAR(1000) NOT NULL,
        DisplayOrder INT NOT NULL
    );

    INSERT INTO @ImageSeed
        (BrandName, ProductName, ImageURL, AltText, SourcePage, DisplayOrder)
    VALUES
    (
        N'Samsung', N'Galaxy S26 Ultra',
        N'https://images.samsung.com/eg/smartphones/galaxy-s26-ultra/images/galaxy-s26-ultra-features-kv.jpg?imbypass=true',
        N'Samsung Galaxy S26 Ultra - official product image',
        N'https://www.samsung.com/eg/smartphones/galaxy-s26-ultra/', 1
    ),
    (
        N'Apple', N'iPhone 17',
        N'https://www.apple.com/v/iphone-17/k/images/overview/welcome/hero_startframe__e9e7pcnguyqi_xlarge.jpg',
        N'Apple iPhone 17 - official product image',
        N'https://www.apple.com/eg/iphone-17/', 1
    ),
    (
        N'Xiaomi', N'Redmi Note 17',
        N'https://i02.appmifile.com/mi-com-product/fly-birds/redmi-note-17/pc/bg-screen01.png',
        N'Xiaomi REDMI Note 17 - official product image',
        N'https://www.mi.com/eg/product/redmi-note-17/', 1
    ),
    (
        N'Xiaomi', N'Xiaomi 15T Pro',
        N'https://i02.appmifile.com/mi-com-product/fly-birds/xiaomi-15t-pro/pc/43ae224614d1cd4bd3d99d187ef0feca.jpg',
        N'Xiaomi 15T Pro - official product image',
        N'https://www.mi.com/global/product/xiaomi-15t-pro/', 1
    ),
    (
        N'HONOR', N'Magic8 Pro',
        N'https://www-file.honor.com/content/dam/honor/common/products/honor-magic8-pro/imgs/section-kv/aistar-white-1.svg',
        N'HONOR Magic8 Pro - official product key visual',
        N'https://www.honor.com/global/phones/honor-magic8-pro/', 1
    ),
    (
        N'OPPO', N'A6x',
        N'https://www.oppo.com/content/dam/oppo/product-asset-library/a/a6-series/a6x/en/blue-purple-violet/v2/images/pc/kv-remark.svg',
        N'OPPO A6x - official product key visual',
        N'https://www.oppo.com/eg-en/smartphones/series-a/a6x/', 1
    );

    /* Validate that every target product exists before inserting anything. */
    IF EXISTS
    (
        SELECT 1
        FROM @ImageSeed s
        LEFT JOIN dbo.Brand b ON LTRIM(RTRIM(b.BrandName)) = s.BrandName
        LEFT JOIN dbo.Product p
            ON p.BrandID = b.BrandID
           AND LTRIM(RTRIM(p.ProductName)) = s.ProductName
        WHERE p.ProductID IS NULL
    )
    BEGIN
        SELECT s.BrandName, s.ProductName
        FROM @ImageSeed s
        LEFT JOIN dbo.Brand b ON LTRIM(RTRIM(b.BrandName)) = s.BrandName
        LEFT JOIN dbo.Product p
            ON p.BrandID = b.BrandID
           AND LTRIM(RTRIM(p.ProductName)) = s.ProductName
        WHERE p.ProductID IS NULL;

        THROW 51002, 'One or more target products were not found. No images were inserted.', 1;
    END;

    INSERT INTO dbo.ProductImage
        (ProductID, VariantID, ImageURL, AltText, IsPrimary, DisplayOrder)
    SELECT
        p.ProductID,
        NULL,
        s.ImageURL,
        s.AltText,
        CASE WHEN NOT EXISTS
        (
            SELECT 1
            FROM dbo.ProductImage existingPrimary
            WHERE existingPrimary.ProductID = p.ProductID
              AND existingPrimary.IsPrimary = 1
        ) THEN 1 ELSE 0 END,
        s.DisplayOrder
    FROM @ImageSeed s
    INNER JOIN dbo.Brand b
        ON LTRIM(RTRIM(b.BrandName)) = s.BrandName
    INNER JOIN dbo.Product p
        ON p.BrandID = b.BrandID
       AND LTRIM(RTRIM(p.ProductName)) = s.ProductName
    WHERE NOT EXISTS
    (
        SELECT 1
        FROM dbo.ProductImage pi
        WHERE pi.ProductID = p.ProductID
          AND pi.ImageURL = s.ImageURL
    );

    COMMIT TRANSACTION;

    PRINT 'Smartphone image batch 1 completed.';

    SELECT
        b.BrandName,
        p.ProductName,
        pi.ImageURL,
        pi.IsPrimary,
        pi.DisplayOrder
    FROM dbo.ProductImage pi
    INNER JOIN dbo.Product p ON p.ProductID = pi.ProductID
    INNER JOIN dbo.Brand b ON b.BrandID = p.BrandID
    WHERE (b.BrandName = N'Samsung' AND p.ProductName = N'Galaxy S26 Ultra')
       OR (b.BrandName = N'Apple' AND p.ProductName = N'iPhone 17')
       OR (b.BrandName = N'Xiaomi' AND p.ProductName IN (N'Redmi Note 17', N'Xiaomi 15T Pro'))
       OR (b.BrandName = N'HONOR' AND p.ProductName = N'Magic8 Pro')
       OR (b.BrandName = N'OPPO' AND p.ProductName = N'A6x')
    ORDER BY b.BrandName, p.ProductName, pi.DisplayOrder;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;
GO
