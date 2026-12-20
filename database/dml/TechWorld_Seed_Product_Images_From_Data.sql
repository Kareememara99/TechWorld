/*
    TechWorld - Product Images Seed (matched from supplied product datasets)

    Image coverage in this script: 61 catalog products.
    Sources:
      - Uploaded archive: Amazon Egypt and Noon Egypt product image links.
      - Existing official product image links retained from the previous verified seed.
    No generated SVG/placeholders are included.

    Matching:
      - Matches BrandName + ProductName (or BrandName-prefixed ProductName).
      - Does not fail the entire import when a product is absent/mismatched.
      - Reports any seed products that could not be matched.
    Safe to re-run:
      - Skips an existing ProductID + ImageURL pair.
      - Never replaces an existing primary image.
*/
USE TechWorldDB;
GO
SET NOCOUNT ON;
SET XACT_ABORT ON;

DECLARE @ImageSeed TABLE
(
    BrandName    NVARCHAR(100)  NOT NULL,
    ProductName  NVARCHAR(200)  NOT NULL,
    ImageURL     NVARCHAR(1000) NOT NULL,
    AltText      NVARCHAR(250)  NOT NULL,
    SourcePage   NVARCHAR(1000) NOT NULL,
    ImageSource  NVARCHAR(50)   NOT NULL
);

INSERT INTO @ImageSeed
    (BrandName, ProductName, ImageURL, AltText, SourcePage, ImageSource)
VALUES
        (N'Samsung', N'Galaxy A08', N'https://m.media-amazon.com/images/I/41VgseRzghL._AC_SL1300_.jpg', N'Samsung Galaxy A08 product image', N'https://www.amazon.eg/-/en/dp/B0HKZJ1RYQ', N'Amazon'),
        (N'Samsung', N'Galaxy A17', N'https://m.media-amazon.com/images/I/31e3IgRAJVL._AC_.jpg', N'Samsung Galaxy A17 product image', N'https://www.amazon.eg/-/en/dp/B0HQWV2XN1', N'Amazon'),
        (N'Samsung', N'Galaxy A27 5G', N'https://m.media-amazon.com/images/I/214zgDDnd1L._AC_.jpg', N'Samsung Galaxy A27 5G product image', N'https://www.amazon.eg/-/en/dp/B0H4LK4CNR', N'Amazon'),
        (N'Samsung', N'Galaxy A37 5G', N'https://m.media-amazon.com/images/I/41bwGOZ2R5L._AC_.jpg', N'Samsung Galaxy A37 5G product image', N'https://www.amazon.eg/-/en/dp/B0HL5B1R3S', N'Amazon'),
        (N'Samsung', N'Galaxy A57 5G', N'https://m.media-amazon.com/images/I/6155apmBzwL._AC_SL1500_.jpg', N'Samsung Galaxy A57 5G product image', N'https://www.amazon.eg/-/en/dp/B0GSVY584Z', N'Amazon'),
        (N'Samsung', N'Galaxy S26 Ultra', N'https://m.media-amazon.com/images/I/31Mq1GKbaRL._AC_.jpg', N'Samsung Galaxy S26 Ultra product image', N'https://www.amazon.eg/-/en/dp/B0GQCBR7QT', N'Amazon'),
        (N'Apple', N'iPhone 16', N'https://m.media-amazon.com/images/I/61+GLqbh-cL._AC_SL1500_.jpg', N'Apple iPhone 16 product image', N'https://www.amazon.eg/-/en/dp/B0DGHP6V8V', N'Amazon'),
        (N'Apple', N'iPhone 17', N'https://m.media-amazon.com/images/I/615jxZTwL5L._AC_SL1500_.jpg', N'Apple iPhone 17 product image', N'https://www.amazon.eg/-/en/dp/B0FQFKG4Y1', N'Amazon'),
        (N'Apple', N'iPhone 17 Pro', N'https://m.media-amazon.com/images/I/615szeYqyUL._AC_SL1500_.jpg', N'Apple iPhone 17 Pro product image', N'https://www.amazon.eg/-/en/dp/B0FQFZM6QC', N'Amazon'),
        (N'Apple', N'iPhone 17 Pro Max', N'https://m.media-amazon.com/images/I/61RuWaEMZ6L._AC_SL1500_.jpg', N'Apple iPhone 17 Pro Max product image', N'https://www.amazon.eg/-/en/dp/B0FQFH63DX', N'Amazon'),
        (N'Xiaomi', N'Redmi 17', N'https://m.media-amazon.com/images/I/41HonIwIJHL._AC_.jpg', N'Xiaomi Redmi 17 product image', N'https://www.amazon.eg/-/en/dp/B0HQJSBXPV', N'Amazon'),
        (N'Xiaomi', N'Redmi Note 15', N'https://m.media-amazon.com/images/I/61PQVh0bhmL._AC_SL1500_.jpg', N'Xiaomi Redmi Note 15 product image', N'https://www.amazon.eg/-/en/dp/B0G6V7GPNV', N'Amazon'),
        (N'Xiaomi', N'Redmi Note 17', N'https://m.media-amazon.com/images/I/51IrvHIyWJL._AC_.jpg', N'Xiaomi Redmi Note 17 product image', N'https://www.amazon.eg/-/en/dp/B0HLY1RR9Y', N'Amazon'),
        (N'Xiaomi', N'Xiaomi 15T Pro', N'https://i02.appmifile.com/mi-com-product/fly-birds/xiaomi-15t-pro/pc/43ae224614d1cd4bd3d99d187ef0feca.jpg', N'Xiaomi 15T Pro - official product image', N'https://www.mi.com/global/product/xiaomi-15t-pro/', N'Existing official URL'),
        (N'HONOR', N'X5c Plus', N'https://m.media-amazon.com/images/I/61exS6m4ZGL._AC_SL1500_.jpg', N'HONOR X5c Plus product image', N'https://www.amazon.eg/-/en/dp/B0FS7YYYVM', N'Amazon'),
        (N'HONOR', N'X9d', N'https://m.media-amazon.com/images/I/61F8XPZCrzL._AC_SL1091_.jpg', N'HONOR X9d product image', N'https://www.amazon.eg/-/en/dp/B0FYFTRX8Z', N'Amazon'),
        (N'HONOR', N'HONOR 600', N'https://m.media-amazon.com/images/I/619DSbQTBrL._AC_SL1500_.jpg', N'HONOR HONOR 600 product image', N'https://www.amazon.eg/-/en/dp/B0GZCJP7D2', N'Amazon'),
        (N'HONOR', N'Magic8 Pro', N'https://m.media-amazon.com/images/I/61MxXccfyRL._AC_SL1500_.jpg', N'HONOR Magic8 Pro product image', N'https://www.amazon.eg/-/en/dp/B0GCJ8532H', N'Amazon'),
        (N'OPPO', N'A6', N'https://m.media-amazon.com/images/I/411M8-FIXnL._AC_SX679_.jpg', N'OPPO A6 product image', N'https://www.amazon.eg/-/en/dp/B0HGLMVLYZ', N'Amazon'),
        (N'OPPO', N'A6x', N'https://m.media-amazon.com/images/I/41+DrNshWKL._AC_SX679_.jpg', N'OPPO A6x product image', N'https://www.amazon.eg/-/en/dp/B0GD8YY8L9', N'Amazon'),
        (N'ASUS', N'TUF Gaming F16', N'https://m.media-amazon.com/images/I/517WvkOPWrL._AC_SL1024_.jpg', N'ASUS TUF Gaming F16 product image', N'https://www.amazon.eg/-/en/dp/B0GNK1GSHX', N'Amazon'),
        (N'ASUS', N'ROG Zephyrus G16', N'https://f.nooncdn.com/p/pzsku/ZFF667E36BFCCA6A38A4EZ/45/_/1795355641/c6ce6b9b-8151-4251-abbb-159ff3e2cb01.jpg', N'ASUS ROG Zephyrus G16 product image', N'https://www.noon.com/egypt-en/rog-zephyrus-g16-gu606ax-pl321w-laptop-with-16-inch-2-5k-intel-core-ultra-9-386h-32-gigabyte-1-terabyte-ssd-geforce-rtx-5090-eclipse-gray/N72965094V/p/', N'Noon'),
        (N'ASUS', N'Vivobook 16', N'https://f.nooncdn.com/p/pzsku/Z065982411FE46C63C111Z/45/_/1784038493/dbf12a8b-e680-4ade-9a61-703766e6cdcb.jpg', N'ASUS Vivobook 16 product image', N'https://www.noon.com/egypt-en/vivobook-16-x1607qa-mb155w-laptop-with-16-inch-wuxga-snapdragon-x-x1-26-100-16-gigabyte-512-gigabyte-ssd-qualcomm-adreno-cool-silver/N70386253V/p/', N'Noon'),
        (N'ASUS', N'Zenbook 14', N'https://m.media-amazon.com/images/I/312EiQipJwL._AC_.jpg', N'ASUS Zenbook 14 product image', N'https://www.amazon.eg/-/en/dp/B0HSN8PX1L', N'Amazon'),
        (N'Lenovo', N'LOQ 15', N'https://f.nooncdn.com/p/pzsku/Z11745BB14DD2A8C26F13Z/45/_/1780914604/c7886e4c-fe58-47f1-85a9-52aeadc25085.jpg', N'Lenovo LOQ 15 product image', N'https://www.noon.com/egypt-en/loq-15-upgraded-version-laptop-with-15-6-inch-display-core-i7-13650hx-processor-16gb-ram-512gb-ssd-6gb-nvidia-geforce-rtx-4050-graphics-card-windows-11-home-lenovo-loq-m100-rgb-mouse-english-luna-grey/N70055531V/p/', N'Noon'),
        (N'Lenovo', N'Legion 5', N'https://m.media-amazon.com/images/I/71FDjdybCJL._AC_SL1500_.jpg', N'Lenovo Legion 5 product image', N'https://www.amazon.eg/-/en/dp/B0GSBNXNSM', N'Amazon'),
        (N'HP', N'Victus 15', N'https://m.media-amazon.com/images/I/31VCDjULZBL._AC_.jpg', N'HP Victus 15 product image', N'https://www.amazon.eg/-/en/dp/B0HSSFFX9M', N'Amazon'),
        (N'HP', N'OmniBook 5', N'https://m.media-amazon.com/images/I/41l-3lAGlUL._AC_SX679_.jpg', N'HP OmniBook 5 product image', N'https://www.amazon.eg/-/en/dp/B0H6JRV63L', N'Amazon'),
        (N'HP', N'ProBook 450', N'https://f.nooncdn.com/p/pzsku/Z32C95A1FC58DF8C90FADZ/45/_/1780306808/c39de9a4-0e3d-4927-8204-834172ba229a.jpg', N'HP ProBook 450 product image', N'https://www.noon.com/egypt-en/N53375395A/p/', N'Noon'),
        (N'Dell', N'Inspiron 15', N'https://m.media-amazon.com/images/I/51bgIbas7WL._AC_SX679_.jpg', N'Dell Inspiron 15 product image', N'https://www.amazon.eg/-/en/dp/B0F92Y816Y', N'Amazon'),
        (N'Acer', N'Aspire 5', N'https://m.media-amazon.com/images/I/71JJlkLRNYL._AC_SL1500_.jpg', N'Acer Aspire 5 product image', N'https://www.amazon.eg/-/en/dp/B0DFDN558V', N'Amazon'),
        (N'Apple', N'MacBook Air 13-inch', N'https://m.media-amazon.com/images/I/41NlRv-bR2L._AC_SL1400_.jpg', N'Apple MacBook Air 13-inch product image', N'https://www.amazon.eg/-/en/dp/B0DZDG4MNV', N'Amazon'),
        (N'Apple', N'iPad (A16)', N'https://m.media-amazon.com/images/I/616FFqht2sL._AC_SL1500_.jpg', N'Apple iPad (A16) product image', N'https://www.amazon.eg/-/en/dp/B0DZ7WF87P', N'Amazon'),
        (N'Apple', N'iPad Air 11-inch', N'https://m.media-amazon.com/images/I/315jRBFIO4L._AC_.jpg', N'Apple iPad Air 11-inch product image', N'https://www.amazon.eg/-/en/dp/B0DZ76Y2MJ', N'Amazon'),
        (N'Apple', N'iPad Pro 11-inch', N'https://m.media-amazon.com/images/I/612hCFBXr-L._AC_SL1500_.jpg', N'Apple iPad Pro 11-inch product image', N'https://www.amazon.eg/-/en/dp/B0FWD6LVD4', N'Amazon'),
        (N'Samsung', N'Galaxy Tab S10 FE', N'https://m.media-amazon.com/images/I/512LnXw2b4L._AC_SL1500_.jpg', N'Samsung Galaxy Tab S10 FE product image', N'https://www.amazon.eg/-/en/dp/B0F1DF52KK', N'Amazon'),
        (N'Samsung', N'Galaxy Tab S10 Ultra', N'https://m.media-amazon.com/images/I/41NaR4CAJGL._AC_SL1100_.jpg', N'Samsung Galaxy Tab S10 Ultra product image', N'https://www.amazon.eg/-/en/dp/B0DJ54X5GK', N'Amazon'),
        (N'Samsung', N'Galaxy Tab A9+', N'https://f.nooncdn.com/p/pzsku/Z1F9E2C415A395C41E09BZ/45/_/1772091218/c723b4f1-192b-4d0e-955c-5d0f377d5060.jpg', N'Samsung Galaxy Tab A9+ product image', N'https://www.noon.com/egypt-en/N70015335V/p/', N'Noon'),
        (N'Xiaomi', N'Redmi Pad 2', N'https://m.media-amazon.com/images/I/31BWnsbnx4L._AC_SL1080_.jpg', N'Xiaomi Redmi Pad 2 product image', N'https://www.amazon.eg/-/en/dp/B0FCC15BLK', N'Amazon'),
        (N'Xiaomi', N'Xiaomi Pad 7', N'https://m.media-amazon.com/images/I/716O2Bu+KqL._AC_SL1500_.jpg', N'Xiaomi Xiaomi Pad 7 product image', N'https://www.amazon.eg/-/en/dp/B0DXV5KQKM', N'Amazon'),
        (N'Lenovo', N'Tab P12', N'https://m.media-amazon.com/images/I/4189ei2l4fL._AC_SL1000_.jpg', N'Lenovo Tab P12 product image', N'https://www.amazon.eg/-/en/dp/B0DBWPVC8N', N'Amazon'),
        (N'HONOR', N'Pad 10', N'https://f.nooncdn.com/p/pzsku/Z053376BAD3B88B24174BZ/45/_/1788422046/f56e536e-7afc-4eb7-a457-a2d4d0f6868b.jpg?width=800', N'HONOR Pad 10 product image', N'https://www.noon.com/egypt-en/pad-10-grey-8gb-ram-256gb-wi-fi-with-free-keyboard-middle-east-version/N70185364V/p/?o=ef089e78376bdf6d', N'Noon'),
        (N'Apple', N'AirPods Pro 3', N'https://www.apple.com/v/airpods-pro/t/images/overview/welcome/hero__b0eal3mn03ua_large.jpg', N'Apple AirPods Pro 3 - official product image', N'https://www.apple.com/eg/airpods-pro/', N'Existing official URL'),
        (N'Samsung', N'Galaxy Buds3 Pro', N'https://api.samsungmobilepress.com/file/09FC383E8EC6A41CFFD9A27F7160B0DCABFDD590D1E7BD5C8E1072BD130236641BFF3BDB2F706049E6CBF2C9082BBC8B1F8944FCE143A7EFB5CB7024889DB2483574C5B2372F0550B76CC52F1BB6B65908E2A4E2D71968A49D57EFC650113608D5AB7C6E6FD1221D0845378716AB77A0D23BB6C2F797F1E01ED6E072803244BE', N'Samsung Galaxy Buds3 Pro - official product image', N'https://api.samsungmobilepress.com/media-assets/galaxy-buds3-pro', N'Existing official URL'),
        (N'Sony', N'WH-1000XM6', N'https://sony.scene7.com/is/image/sonyglobalsolutions/WH1000XM6_PrimaryTout_0pt-image16-d?$originalDimensions$=&fmt=png-alpha', N'Sony WH-1000XM6 - official product image', N'https://www.sony.com/en-eg/headphones/products/wh-1000xm6', N'Existing official URL'),
        (N'Sony', N'WF-1000XM5', N'https://sony.scene7.com/is/image/sonyglobalsolutions/11-28?$large360ViewerImage$=', N'Sony WF-1000XM5 - official product image', N'https://www.sony.com/en-eg/headphones/products/wf-1000xm5', N'Existing official URL'),
        (N'JBL', N'Tune 770NC', N'https://www.jbl.com/dw/image/v2/BFND_PRD/on/demandware.static/-/Sites-masterCatalog_Harman/default/dwb041313a/1.JBL_Tune_770NC_Product%20Image_Hero_Blue.png?sh=535&sw=535', N'JBL Tune 770NC - official blue product image', N'https://www.jbl.com/TUNE770NC.html', N'Existing official URL'),
        (N'Anker', N'Soundcore Liberty 4 NC', N'https://cdn.shopify.com/s/files/1/0516/3761/6830/files/A3947Z11_4088025e-9f6e-4ec4-ad98-69d8d7dbf357_3840x.png?v=1749638576', N'Anker Soundcore Liberty 4 NC - official product image', N'https://www.soundcore.com/products/liberty-4-nc-a3947z11', N'Existing official URL'),
        (N'Apple', N'Watch Series 11', N'https://m.media-amazon.com/images/I/61CKe02e2yL._AC_SL1500_.jpg', N'Apple Watch Series 11 product image', N'https://www.amazon.eg/-/en/dp/B0FQFGH688', N'Amazon'),
        (N'Apple', N'Watch SE 3', N'https://m.media-amazon.com/images/I/618gThcOMOL._AC_SL1500_.jpg', N'Apple Watch SE 3 product image', N'https://www.amazon.eg/-/en/dp/B0FQF9T68C', N'Amazon'),
        (N'Apple', N'Watch Ultra 3', N'https://m.media-amazon.com/images/I/61F6KndnWoL._AC_SL1500_.jpg', N'Apple Watch Ultra 3 product image', N'https://www.amazon.eg/-/en/dp/B0FQFLWQ11', N'Amazon'),
        (N'Samsung', N'Galaxy Watch8', N'https://m.media-amazon.com/images/I/21EltYYFGrL._AC_.jpg', N'Samsung Galaxy Watch8 product image', N'https://www.amazon.eg/-/en/dp/B0FG8F9L6M', N'Amazon'),
        (N'Samsung', N'Galaxy Watch8 Classic', N'https://m.media-amazon.com/images/I/41xy91CH15L._AC_.jpg', N'Samsung Galaxy Watch8 Classic product image', N'https://www.amazon.eg/-/en/dp/B0FBSCD5HV', N'Amazon'),
        (N'Huawei', N'Watch GT 6', N'https://m.media-amazon.com/images/I/71G8jhb86rL._AC_SL1500_.jpg', N'Huawei Watch GT 6 product image', N'https://www.amazon.eg/-/en/dp/B0FQPG9DKM', N'Amazon'),
        (N'Huawei', N'Watch Fit 4 Pro', N'https://m.media-amazon.com/images/I/61aSZoTc0vL._AC_SX679_.jpg', N'Huawei Watch Fit 4 Pro product image', N'https://www.amazon.eg/-/en/dp/B0F9HH1T9L', N'Amazon'),
        (N'Xiaomi', N'Watch S4', N'https://m.media-amazon.com/images/I/61EDzD3o+SL._AC_SL1000_.jpg', N'Xiaomi Watch S4 product image', N'https://www.amazon.eg/-/en/dp/B0DSGLPKCC', N'Amazon'),
        (N'Anker', N'Nano Charger 30W', N'https://cdn.shopify.com/s/files/1/0493/9834/9974/files/SKU-04-Phantom_Black.png?v=1764228261&width=3840', N'Anker Nano Charger 30W - official product image', N'https://www.anker.com/products/a2147', N'Existing official URL'),
        (N'Anker', N'Prime Charger 100W', N'https://cdn.shopify.com/s/files/1/0493/9834/9974/files/A2688141_Rich_image_TD01_US_2000x2000px_V1-removebg-preview.png?v=1737944482&width=3840', N'Anker Prime Charger 100W - official product image', N'https://www.anker.com/products/a2688-anker-prime-charger-100w-3-ports-gan', N'Existing official URL'),
        (N'Baseus', N'GaN5 Pro 65W', N'https://www.baseus.com/cdn/shop/files/Baseus_GaN5_Pro_Flat_Wall_Charger_65W_00_1200x.jpg?v=1682664468', N'Baseus GaN5 Pro 65W - official product image', N'https://www.baseus.com/products/gan5-pro-flat-wall-charger-65w', N'Existing official URL'),
        (N'Razer', N'DeathAdder V3', N'https://assets2.razerzone.com/images/pnx.assets/bf7ea91398b704ea710dfad671d185b9/razer-deathadder-v3-hero-desktop.webp', N'Razer DeathAdder V3 - official product image', N'https://www.razer.com/gaming-mice/razer-deathadder-v3', N'Existing official URL'),
        (N'Samsung', N'Odyssey G5 27-inch', N'https://m.media-amazon.com/images/I/71l3vEp4Z2S._AC_SL1500_.jpg', N'Samsung Odyssey G5 27-inch product image', N'https://www.amazon.eg/-/en/dp/B093QH5B7B', N'Amazon');

DECLARE @Resolved TABLE
(
    ProductID    INT NOT NULL,
    BrandName    NVARCHAR(100) NOT NULL,
    ProductName  NVARCHAR(200) NOT NULL,
    ImageURL     NVARCHAR(1000) NOT NULL,
    AltText      NVARCHAR(250) NOT NULL,
    SourcePage   NVARCHAR(1000) NOT NULL,
    ImageSource  NVARCHAR(50) NOT NULL
);

DECLARE @InsertedCount INT = 0;

BEGIN TRY
    BEGIN TRANSACTION;

    INSERT INTO @Resolved
        (ProductID, BrandName, ProductName, ImageURL, AltText, SourcePage, ImageSource)
    SELECT
        matched.ProductID,
        s.BrandName,
        s.ProductName,
        s.ImageURL,
        s.AltText,
        s.SourcePage,
        s.ImageSource
    FROM @ImageSeed AS s
    CROSS APPLY
    (
        SELECT TOP (1) p.ProductID
        FROM dbo.Brand AS b
        INNER JOIN dbo.Product AS p
            ON p.BrandID = b.BrandID
        WHERE UPPER(LTRIM(RTRIM(b.BrandName))) = UPPER(LTRIM(RTRIM(s.BrandName)))
          AND
          (
              UPPER(LTRIM(RTRIM(p.ProductName))) = UPPER(LTRIM(RTRIM(s.ProductName)))
              OR
              UPPER(LTRIM(RTRIM(p.ProductName))) =
                  UPPER(LTRIM(RTRIM(CONCAT(s.BrandName, N' ', s.ProductName))))
          )
        ORDER BY
            CASE
                WHEN UPPER(LTRIM(RTRIM(p.ProductName))) = UPPER(LTRIM(RTRIM(s.ProductName)))
                    THEN 0
                ELSE 1
            END,
            p.ProductID
    ) AS matched;

    INSERT INTO dbo.ProductImage
        (ProductID, VariantID, ImageURL, AltText, IsPrimary, DisplayOrder)
    SELECT
        r.ProductID,
        NULL,
        r.ImageURL,
        r.AltText,
        CASE
            WHEN EXISTS
            (
                SELECT 1
                FROM dbo.ProductImage AS existingPrimary
                WHERE existingPrimary.ProductID = r.ProductID
                  AND existingPrimary.IsPrimary = 1
            )
            THEN 0
            ELSE 1
        END,
        1
    FROM @Resolved AS r
    WHERE NOT EXISTS
    (
        SELECT 1
        FROM dbo.ProductImage AS existingImage
        WHERE existingImage.ProductID = r.ProductID
          AND existingImage.ImageURL = r.ImageURL
    );

    SET @InsertedCount = @@ROWCOUNT;

    COMMIT TRANSACTION;

    SELECT
        @InsertedCount AS ImagesInserted,
        (SELECT COUNT(*) FROM @Resolved) AS SeedProductsMatched,
        (SELECT COUNT(*) FROM @ImageSeed) AS SeedProductsProvided,
        (SELECT COUNT(*) FROM @ImageSeed) -
        (SELECT COUNT(*) FROM @Resolved) AS SeedProductsNotMatched;

    /* Products from this image seed that were not found in the current database. */
    SELECT
        s.BrandName,
        s.ProductName,
        s.ImageSource,
        s.SourcePage
    FROM @ImageSeed AS s
    WHERE NOT EXISTS
    (
        SELECT 1
        FROM @Resolved AS r
        WHERE r.BrandName = s.BrandName
          AND r.ProductName = s.ProductName
          AND r.ImageURL = s.ImageURL
    )
    ORDER BY s.BrandName, s.ProductName;

    /* Catalog products that still have no image after this import. */
    SELECT
        b.BrandName,
        p.ProductName,
        p.ProductID
    FROM dbo.Product AS p
    INNER JOIN dbo.Brand AS b
        ON b.BrandID = p.BrandID
    WHERE NOT EXISTS
    (
        SELECT 1
        FROM dbo.ProductImage AS pi
        WHERE pi.ProductID = p.ProductID
    )
    ORDER BY b.BrandName, p.ProductName;

END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;

    THROW;
END CATCH;
GO
