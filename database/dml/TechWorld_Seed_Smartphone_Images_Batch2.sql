/*
    TechWorld - Smartphone Product Images (Batch 2)
    Database: TechWorldDB

    Official manufacturer image assets identified from product/newsroom pages.
    Safe to re-run: existing ProductID + ImageURL pairs are not duplicated.

    Notes:
    - Product-level images (VariantID = NULL), not colour-specific images.
    - iPhone 17 Pro and iPhone 17 Pro Max use the same official family image.
    - HONOR and Xiaomi image assets are direct official CDN files.
    - Manufacturer/CDN hotlink availability can change.
*/
USE TechWorldDB;
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;

BEGIN TRY
    BEGIN TRANSACTION;

    DECLARE @ImageSeed TABLE
    (
        BrandName    NVARCHAR(100)  NOT NULL,
        ProductName  NVARCHAR(200)  NOT NULL,
        ImageURL     NVARCHAR(1000) NOT NULL,
        AltText      NVARCHAR(250)  NOT NULL,
        SourcePage   NVARCHAR(1000) NOT NULL,
        DisplayOrder INT NOT NULL
    );

    INSERT INTO @ImageSeed
        (BrandName, ProductName, ImageURL, AltText, SourcePage, DisplayOrder)
    VALUES
    (
        N'Apple', N'iPhone 16',
        N'https://www.apple.com/newsroom/images/2024/09/apple-introduces-iphone-16-and-iphone-16-plus/article/Apple-iPhone-16-hero-240909_inline.jpg.large.jpg',
        N'Apple iPhone 16 - official product image',
        N'https://www.apple.com/newsroom/2024/09/apple-introduces-iphone-16-and-iphone-16-plus/', 1
    ),
    (
        N'Apple', N'iPhone 17 Pro',
        N'https://www.apple.com/newsroom/images/2025/09/apple-unveils-iphone-17-pro-and-iphone-17-pro-max-the-most-powerful-and-advanced-pro-models-ever/article/Apple-iPhone-17-Pro-cosmic-orange-250909_inline.jpg.large.jpg',
        N'Apple iPhone 17 Pro - official product image',
        N'https://www.apple.com/eg/newsroom/2025/09/apple-unveils-iphone-17-pro-and-iphone-17-pro-max-the-most-powerful-and-advanced-pro-models-ever/', 1
    ),
    (
        N'Apple', N'iPhone 17 Pro Max',
        N'https://www.apple.com/newsroom/images/2025/09/apple-unveils-iphone-17-pro-and-iphone-17-pro-max-the-most-powerful-and-advanced-pro-models-ever/article/Apple-iPhone-17-Pro-cosmic-orange-250909_inline.jpg.large.jpg',
        N'Apple iPhone 17 Pro Max - official iPhone 17 Pro family image',
        N'https://www.apple.com/eg/newsroom/2025/09/apple-unveils-iphone-17-pro-and-iphone-17-pro-max-the-most-powerful-and-advanced-pro-models-ever/', 1
    ),
    (
        N'HONOR', N'X9d',
        N'https://www-file.honor.com/content/dam/honor/common/products/smartphone/honor-x9d/product/imgs/section-kv/honorx9d-kv-productname.svg',
        N'HONOR X9d - official product key visual',
        N'https://www.honor.com/eg/phones/honor-x9d/', 1
    ),
    (
        N'Xiaomi', N'Redmi Note 15',
        N'https://i02.appmifile.com/mi-com-product/fly-birds/redmi-note-15/pc/fdf04b445430d2edc996a8635e545e30.jpg',
        N'Xiaomi REDMI Note 15 - official product image',
        N'https://www.mi.com/global/product/redmi-note-15/', 1
    );

    /* Validate all target products before inserting any image. */
    IF EXISTS
    (
        SELECT 1
        FROM @ImageSeed s
        LEFT JOIN dbo.Brand b
            ON LTRIM(RTRIM(b.BrandName)) = s.BrandName
        LEFT JOIN dbo.Product p
            ON p.BrandID = b.BrandID
           AND LTRIM(RTRIM(p.ProductName)) = s.ProductName
        WHERE p.ProductID IS NULL
    )
    BEGIN
        SELECT s.BrandName, s.ProductName
        FROM @ImageSeed s
        LEFT JOIN dbo.Brand b
            ON LTRIM(RTRIM(b.BrandName)) = s.BrandName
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

    PRINT 'Smartphone image batch 2 completed.';

    SELECT
        b.BrandName,
        p.ProductName,
        pi.ImageURL,
        pi.IsPrimary,
        pi.DisplayOrder
    FROM dbo.ProductImage pi
    INNER JOIN dbo.Product p ON p.ProductID = pi.ProductID
    INNER JOIN dbo.Brand b ON b.BrandID = p.BrandID
    WHERE (b.BrandName = N'Apple' AND p.ProductName IN (N'iPhone 16', N'iPhone 17 Pro', N'iPhone 17 Pro Max'))
       OR (b.BrandName = N'HONOR' AND p.ProductName = N'X9d')
       OR (b.BrandName = N'Xiaomi' AND p.ProductName = N'Redmi Note 15')
    ORDER BY b.BrandName, p.ProductName, pi.DisplayOrder;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;
GO
