/* TechWorld catalog seed: 108 products + 204 variants
   IMPORTANT: This is DEMO seed data. Prices and stock are synthetic.
   Verify model names, regional configurations, colors and specifications
   before using this catalog as real commercial data.
   Image URLs are intentionally not inserted; no image files/URLs were verified.
*/
USE TechWorldDB;
GO
SET NOCOUNT ON;
SET XACT_ABORT ON;

BEGIN TRY
    BEGIN TRANSACTION;

    /* Insert products. Existing ProductName entries are preserved. */
    DECLARE @ProductSeed TABLE
    (
        SeedProductID INT NOT NULL PRIMARY KEY,
        CategoryName NVARCHAR(100) NOT NULL,
        BrandName NVARCHAR(100) NOT NULL,
        ProductName NVARCHAR(200) NOT NULL,
        [Description] NVARCHAR(MAX) NULL
    );

    INSERT INTO @ProductSeed (SeedProductID, CategoryName, BrandName, ProductName, [Description])
    VALUES
    (1001, N'Smartphones', N'Samsung', N'Galaxy A08', N'Samsung Galaxy A08 — product listing for TechWorld.'),
    (1002, N'Smartphones', N'Samsung', N'Galaxy A17', N'Samsung Galaxy A17 — product listing for TechWorld.'),
    (1003, N'Smartphones', N'Samsung', N'Galaxy A27 5G', N'Samsung Galaxy A27 5G — product listing for TechWorld.'),
    (1004, N'Smartphones', N'Samsung', N'Galaxy A37 5G', N'Samsung Galaxy A37 5G — product listing for TechWorld.'),
    (1005, N'Smartphones', N'Samsung', N'Galaxy A57 5G', N'Samsung Galaxy A57 5G — product listing for TechWorld.'),
    (1006, N'Smartphones', N'Samsung', N'Galaxy S26 Ultra', N'Samsung Galaxy S26 Ultra — product listing for TechWorld.'),
    (1007, N'Smartphones', N'Apple', N'iPhone 16', N'Apple iPhone 16 — product listing for TechWorld.'),
    (1008, N'Smartphones', N'Apple', N'iPhone 17', N'Apple iPhone 17 — product listing for TechWorld.'),
    (1009, N'Smartphones', N'Apple', N'iPhone 17 Pro', N'Apple iPhone 17 Pro — product listing for TechWorld.'),
    (1010, N'Smartphones', N'Apple', N'iPhone 17 Pro Max', N'Apple iPhone 17 Pro Max — product listing for TechWorld.'),
    (1011, N'Smartphones', N'Xiaomi', N'Redmi 17', N'Xiaomi Redmi 17 — product listing for TechWorld.'),
    (1012, N'Smartphones', N'Xiaomi', N'Redmi Note 15', N'Xiaomi Redmi Note 15 — product listing for TechWorld.'),
    (1013, N'Smartphones', N'Xiaomi', N'Redmi Note 17', N'Xiaomi Redmi Note 17 — product listing for TechWorld.'),
    (1014, N'Smartphones', N'Xiaomi', N'Xiaomi 15T Pro', N'Xiaomi Xiaomi 15T Pro — product listing for TechWorld.'),
    (1015, N'Smartphones', N'HONOR', N'X5c Plus', N'HONOR X5c Plus — product listing for TechWorld.'),
    (1016, N'Smartphones', N'HONOR', N'X9d', N'HONOR X9d — product listing for TechWorld.'),
    (1017, N'Smartphones', N'HONOR', N'HONOR 600', N'HONOR HONOR 600 — product listing for TechWorld.'),
    (1018, N'Smartphones', N'HONOR', N'Magic8 Pro', N'HONOR Magic8 Pro — product listing for TechWorld.'),
    (1019, N'Smartphones', N'OPPO', N'A6', N'OPPO A6 — product listing for TechWorld.'),
    (1020, N'Smartphones', N'OPPO', N'A6x', N'OPPO A6x — product listing for TechWorld.'),
    (1021, N'Laptops', N'ASUS', N'TUF Gaming F16', N'ASUS TUF Gaming F16 — product listing for TechWorld.'),
    (1022, N'Laptops', N'ASUS', N'ROG Zephyrus G16', N'ASUS ROG Zephyrus G16 — product listing for TechWorld.'),
    (1023, N'Laptops', N'ASUS', N'Vivobook 16', N'ASUS Vivobook 16 — product listing for TechWorld.'),
    (1024, N'Laptops', N'ASUS', N'Zenbook 14', N'ASUS Zenbook 14 — product listing for TechWorld.'),
    (1025, N'Laptops', N'Lenovo', N'LOQ 15', N'Lenovo LOQ 15 — product listing for TechWorld.'),
    (1026, N'Laptops', N'Lenovo', N'Legion 5', N'Lenovo Legion 5 — product listing for TechWorld.'),
    (1027, N'Laptops', N'Lenovo', N'IdeaPad Slim 5', N'Lenovo IdeaPad Slim 5 — product listing for TechWorld.'),
    (1028, N'Laptops', N'HP', N'Victus 15', N'HP Victus 15 — product listing for TechWorld.'),
    (1029, N'Laptops', N'HP', N'OmniBook 5', N'HP OmniBook 5 — product listing for TechWorld.'),
    (1030, N'Laptops', N'HP', N'ProBook 450', N'HP ProBook 450 — product listing for TechWorld.'),
    (1031, N'Laptops', N'Dell', N'Inspiron 15', N'Dell Inspiron 15 — product listing for TechWorld.'),
    (1032, N'Laptops', N'Dell', N'XPS 14', N'Dell XPS 14 — product listing for TechWorld.'),
    (1033, N'Laptops', N'Acer', N'Nitro V 16', N'Acer Nitro V 16 — product listing for TechWorld.'),
    (1034, N'Laptops', N'Acer', N'Aspire 5', N'Acer Aspire 5 — product listing for TechWorld.'),
    (1035, N'Laptops', N'Apple', N'MacBook Air 13-inch', N'Apple MacBook Air 13-inch — product listing for TechWorld.'),
    (1036, N'Tablets', N'Apple', N'iPad (A16)', N'Apple iPad (A16) — product listing for TechWorld.'),
    (1037, N'Tablets', N'Apple', N'iPad Air 11-inch', N'Apple iPad Air 11-inch — product listing for TechWorld.'),
    (1038, N'Tablets', N'Apple', N'iPad Pro 11-inch', N'Apple iPad Pro 11-inch — product listing for TechWorld.'),
    (1039, N'Tablets', N'Samsung', N'Galaxy Tab S10 FE', N'Samsung Galaxy Tab S10 FE — product listing for TechWorld.'),
    (1040, N'Tablets', N'Samsung', N'Galaxy Tab S10 Ultra', N'Samsung Galaxy Tab S10 Ultra — product listing for TechWorld.'),
    (1041, N'Tablets', N'Samsung', N'Galaxy Tab A9+', N'Samsung Galaxy Tab A9+ — product listing for TechWorld.'),
    (1042, N'Tablets', N'Xiaomi', N'Redmi Pad 2', N'Xiaomi Redmi Pad 2 — product listing for TechWorld.'),
    (1043, N'Tablets', N'Xiaomi', N'Xiaomi Pad 7', N'Xiaomi Xiaomi Pad 7 — product listing for TechWorld.'),
    (1044, N'Tablets', N'Lenovo', N'Tab P12', N'Lenovo Tab P12 — product listing for TechWorld.'),
    (1045, N'Tablets', N'HONOR', N'Pad 10', N'HONOR Pad 10 — product listing for TechWorld.'),
    (1046, N'Earbuds & Headphones', N'Apple', N'AirPods 4', N'Apple AirPods 4 — product listing for TechWorld.'),
    (1047, N'Earbuds & Headphones', N'Apple', N'AirPods Pro 3', N'Apple AirPods Pro 3 — product listing for TechWorld.'),
    (1048, N'Earbuds & Headphones', N'Samsung', N'Galaxy Buds3', N'Samsung Galaxy Buds3 — product listing for TechWorld.'),
    (1049, N'Earbuds & Headphones', N'Samsung', N'Galaxy Buds3 Pro', N'Samsung Galaxy Buds3 Pro — product listing for TechWorld.'),
    (1050, N'Earbuds & Headphones', N'Sony', N'WH-1000XM6', N'Sony WH-1000XM6 — product listing for TechWorld.'),
    (1051, N'Earbuds & Headphones', N'Sony', N'WF-1000XM5', N'Sony WF-1000XM5 — product listing for TechWorld.'),
    (1052, N'Earbuds & Headphones', N'JBL', N'Tune 770NC', N'JBL Tune 770NC — product listing for TechWorld.'),
    (1053, N'Earbuds & Headphones', N'JBL', N'Wave Buds 2', N'JBL Wave Buds 2 — product listing for TechWorld.'),
    (1054, N'Earbuds & Headphones', N'Anker', N'Soundcore Liberty 4 NC', N'Anker Soundcore Liberty 4 NC — product listing for TechWorld.'),
    (1055, N'Earbuds & Headphones', N'Anker', N'Soundcore Q20i', N'Anker Soundcore Q20i — product listing for TechWorld.'),
    (1056, N'Smartwatches', N'Apple', N'Watch Series 11', N'Apple Watch Series 11 — product listing for TechWorld.'),
    (1057, N'Smartwatches', N'Apple', N'Watch SE 3', N'Apple Watch SE 3 — product listing for TechWorld.'),
    (1058, N'Smartwatches', N'Apple', N'Watch Ultra 3', N'Apple Watch Ultra 3 — product listing for TechWorld.'),
    (1059, N'Smartwatches', N'Samsung', N'Galaxy Watch8', N'Samsung Galaxy Watch8 — product listing for TechWorld.'),
    (1060, N'Smartwatches', N'Samsung', N'Galaxy Watch8 Classic', N'Samsung Galaxy Watch8 Classic — product listing for TechWorld.'),
    (1061, N'Smartwatches', N'Huawei', N'Watch GT 6', N'Huawei Watch GT 6 — product listing for TechWorld.'),
    (1062, N'Smartwatches', N'Huawei', N'Watch Fit 4 Pro', N'Huawei Watch Fit 4 Pro — product listing for TechWorld.'),
    (1063, N'Smartwatches', N'Xiaomi', N'Watch S4', N'Xiaomi Watch S4 — product listing for TechWorld.'),
    (1064, N'Smartwatches', N'Amazfit', N'Active 2', N'Amazfit Active 2 — product listing for TechWorld.'),
    (1065, N'Smartwatches', N'Amazfit', N'Balance 2', N'Amazfit Balance 2 — product listing for TechWorld.'),
    (1066, N'Chargers & Power Banks', N'Anker', N'Nano Charger 30W', N'Anker Nano Charger 30W — product listing for TechWorld.'),
    (1067, N'Chargers & Power Banks', N'Anker', N'Prime Charger 100W', N'Anker Prime Charger 100W — product listing for TechWorld.'),
    (1068, N'Chargers & Power Banks', N'Anker', N'Power Bank 20K 30W', N'Anker Power Bank 20K 30W — product listing for TechWorld.'),
    (1069, N'Chargers & Power Banks', N'UGREEN', N'Nexode 65W Charger', N'UGREEN Nexode 65W Charger — product listing for TechWorld.'),
    (1070, N'Chargers & Power Banks', N'UGREEN', N'Power Bank 145W', N'UGREEN Power Bank 145W — product listing for TechWorld.'),
    (1071, N'Chargers & Power Banks', N'Baseus', N'GaN5 Pro 65W', N'Baseus GaN5 Pro 65W — product listing for TechWorld.'),
    (1072, N'Chargers & Power Banks', N'Baseus', N'Blade 100W Power Bank', N'Baseus Blade 100W Power Bank — product listing for TechWorld.'),
    (1073, N'Chargers & Power Banks', N'Xiaomi', N'33W Charging Combo', N'Xiaomi 33W Charging Combo — product listing for TechWorld.'),
    (1074, N'Chargers & Power Banks', N'Samsung', N'45W Power Adapter', N'Samsung 45W Power Adapter — product listing for TechWorld.'),
    (1075, N'Chargers & Power Banks', N'Anker', N'MagGo Wireless Power Bank', N'Anker MagGo Wireless Power Bank — product listing for TechWorld.'),
    (1076, N'Gaming Accessories', N'Logitech', N'G502 X Gaming Mouse', N'Logitech G502 X Gaming Mouse — product listing for TechWorld.'),
    (1077, N'Gaming Accessories', N'Logitech', N'G Pro X TKL Keyboard', N'Logitech G Pro X TKL Keyboard — product listing for TechWorld.'),
    (1078, N'Gaming Accessories', N'Razer', N'DeathAdder V3', N'Razer DeathAdder V3 — product listing for TechWorld.'),
    (1079, N'Gaming Accessories', N'Razer', N'BlackWidow V4', N'Razer BlackWidow V4 — product listing for TechWorld.'),
    (1080, N'Gaming Accessories', N'HyperX', N'Cloud III Headset', N'HyperX Cloud III Headset — product listing for TechWorld.'),
    (1081, N'Gaming Accessories', N'SteelSeries', N'Arctis Nova 5', N'SteelSeries Arctis Nova 5 — product listing for TechWorld.'),
    (1082, N'Gaming Accessories', N'ASUS', N'ROG Keris II Ace', N'ASUS ROG Keris II Ace — product listing for TechWorld.'),
    (1083, N'Gaming Accessories', N'Logitech', N'G923 Racing Wheel', N'Logitech G923 Racing Wheel — product listing for TechWorld.'),
    (1084, N'Gaming Accessories', N'Sony', N'DualSense Wireless Controller', N'Sony DualSense Wireless Controller — product listing for TechWorld.'),
    (1085, N'Gaming Accessories', N'Microsoft', N'Xbox Wireless Controller', N'Microsoft Xbox Wireless Controller — product listing for TechWorld.'),
    (1086, N'Monitors', N'Samsung', N'Odyssey G5 27-inch', N'Samsung Odyssey G5 27-inch — product listing for TechWorld.'),
    (1087, N'Monitors', N'Samsung', N'ViewFinity S6 27-inch', N'Samsung ViewFinity S6 27-inch — product listing for TechWorld.'),
    (1088, N'Monitors', N'LG', N'UltraGear 27GP850', N'LG UltraGear 27GP850 — product listing for TechWorld.'),
    (1089, N'Monitors', N'LG', N'MyView Smart Monitor 32-inch', N'LG MyView Smart Monitor 32-inch — product listing for TechWorld.'),
    (1090, N'Monitors', N'Dell', N'UltraSharp U2725QE', N'Dell UltraSharp U2725QE — product listing for TechWorld.'),
    (1091, N'Monitors', N'Dell', N'S2722DGM', N'Dell S2722DGM — product listing for TechWorld.'),
    (1092, N'Monitors', N'ASUS', N'TUF Gaming VG27AQ', N'ASUS TUF Gaming VG27AQ — product listing for TechWorld.'),
    (1093, N'Monitors', N'MSI', N'MAG 274QRF QD E2', N'MSI MAG 274QRF QD E2 — product listing for TechWorld.'),
    (1094, N'Storage Devices', N'Samsung', N'990 EVO Plus NVMe SSD', N'Samsung 990 EVO Plus NVMe SSD — product listing for TechWorld.'),
    (1095, N'Storage Devices', N'Samsung', N'T7 Shield Portable SSD', N'Samsung T7 Shield Portable SSD — product listing for TechWorld.'),
    (1096, N'Storage Devices', N'SanDisk', N'Extreme Portable SSD', N'SanDisk Extreme Portable SSD — product listing for TechWorld.'),
    (1097, N'Storage Devices', N'Kingston', N'NV3 NVMe SSD', N'Kingston NV3 NVMe SSD — product listing for TechWorld.'),
    (1098, N'Storage Devices', N'Kingston', N'DataTraveler Exodia USB', N'Kingston DataTraveler Exodia USB — product listing for TechWorld.'),
    (1099, N'Storage Devices', N'Western Digital', N'My Passport HDD', N'WD My Passport HDD — product listing for TechWorld.'),
    (1100, N'Storage Devices', N'Crucial', N'P3 Plus NVMe SSD', N'Crucial P3 Plus NVMe SSD — product listing for TechWorld.'),
    (1101, N'Storage Devices', N'SanDisk', N'Ultra microSDXC', N'SanDisk Ultra microSDXC — product listing for TechWorld.'),
    (1102, N'Networking', N'TP-Link', N'Archer AX55 Wi-Fi 6 Router', N'TP-Link Archer AX55 Wi-Fi 6 Router — product listing for TechWorld.'),
    (1103, N'Networking', N'TP-Link', N'Deco X50 Mesh System', N'TP-Link Deco X50 Mesh System — product listing for TechWorld.'),
    (1104, N'Networking', N'TP-Link', N'Archer BE550 Wi-Fi 7 Router', N'TP-Link Archer BE550 Wi-Fi 7 Router — product listing for TechWorld.'),
    (1105, N'Networking', N'ASUS', N'RT-AX86U Pro Router', N'ASUS RT-AX86U Pro Router — product listing for TechWorld.'),
    (1106, N'Networking', N'D-Link', N'DIR-X3000Z Router', N'D-Link DIR-X3000Z Router — product listing for TechWorld.'),
    (1107, N'Networking', N'Xiaomi', N'Router AX3000T', N'Xiaomi Router AX3000T — product listing for TechWorld.'),
    (1108, N'Networking', N'Huawei', N'WiFi Mesh X3 Pro', N'Huawei WiFi Mesh X3 Pro — product listing for TechWorld.');

    IF EXISTS
    (
        SELECT 1
        FROM @ProductSeed s
        LEFT JOIN dbo.Category c ON c.CategoryName = s.CategoryName
        LEFT JOIN dbo.Brand b ON b.BrandName = s.BrandName
        WHERE c.CategoryID IS NULL OR b.BrandID IS NULL
    )
        THROW 51001, 'A category or brand is missing. Run the Categories & Brands seed script first.', 1;

    INSERT INTO dbo.Product (CategoryID, BrandID, ProductName, [Description])
    SELECT c.CategoryID, b.BrandID, s.ProductName, s.[Description]
    FROM @ProductSeed s
    INNER JOIN dbo.Category c ON c.CategoryName = s.CategoryName
    INNER JOIN dbo.Brand b ON b.BrandName = s.BrandName
    WHERE NOT EXISTS
    (
        SELECT 1 FROM dbo.Product p
        WHERE p.ProductName = s.ProductName
          AND p.CategoryID = c.CategoryID
          AND p.BrandID = b.BrandID
    );

    /* Insert variants. SKU is generated from the seed row, not an official manufacturer SKU. */
    DECLARE @VariantSeed TABLE
    (
        SeedVariantID INT NOT NULL PRIMARY KEY,
        SeedProductID INT NOT NULL,
        Color NVARCHAR(80) NULL,
        Storage NVARCHAR(80) NULL,
        RAM NVARCHAR(80) NULL,
        Size NVARCHAR(80) NULL,
        Price DECIMAL(12,2) NOT NULL,
        StockQuantity INT NOT NULL
    );

    INSERT INTO @VariantSeed
        (SeedVariantID, SeedProductID, Color, Storage, RAM, Size, Price, StockQuantity)
    VALUES
    (5001, 1001, N'Black', N'128 GB', N'12 GB', NULL, 68350.00, 4),
    (5002, 1001, N'Silver', N'256 GB', N'12 GB', NULL, 76550.00, 6),
    (5003, 1002, N'Black', N'128 GB', N'12 GB', NULL, 40800.00, 15),
    (5004, 1002, N'Silver', N'256 GB', N'12 GB', NULL, 45700.00, 4),
    (5005, 1003, N'Black', N'128 GB', N'12 GB', NULL, 19550.00, 0),
    (5006, 1003, N'Silver', N'256 GB', N'12 GB', NULL, 21900.00, 3),
    (5007, 1004, N'Black', N'128 GB', N'12 GB', NULL, 52000.00, 8),
    (5008, 1004, N'Silver', N'256 GB', N'12 GB', NULL, 58250.00, 4),
    (5009, 1005, N'Black', N'128 GB', N'12 GB', NULL, 108400.00, 6),
    (5010, 1005, N'Silver', N'256 GB', N'12 GB', NULL, 121400.00, 8),
    (5011, 1006, N'Black', N'128 GB', N'12 GB', NULL, 22800.00, 15),
    (5012, 1006, N'Silver', N'256 GB', N'12 GB', NULL, 25550.00, 0),
    (5013, 1007, N'Black', N'128 GB', N'Not customer-selectable', NULL, 23100.00, 3),
    (5014, 1007, N'White', N'256 GB', N'Not customer-selectable', NULL, 25850.00, 2),
    (5015, 1008, N'Black', N'128 GB', N'Not customer-selectable', NULL, 111100.00, 15),
    (5016, 1008, N'White', N'256 GB', N'Not customer-selectable', NULL, 124450.00, 15),
    (5017, 1009, N'Black', N'256 GB', N'Not customer-selectable', NULL, 101500.00, 3),
    (5018, 1009, N'White', N'512 GB', N'Not customer-selectable', NULL, 113700.00, 6),
    (5019, 1010, N'Black', N'256 GB', N'Not customer-selectable', NULL, 70500.00, 1),
    (5020, 1010, N'White', N'512 GB', N'Not customer-selectable', NULL, 78950.00, 4),
    (5021, 1011, N'Black', N'128 GB', N'12 GB', NULL, 55050.00, 15),
    (5022, 1011, N'Blue', N'256 GB', N'12 GB', NULL, 61650.00, 12),
    (5023, 1012, N'Black', N'128 GB', N'12 GB', NULL, 82350.00, 2),
    (5024, 1012, N'Blue', N'256 GB', N'12 GB', NULL, 92250.00, 8),
    (5025, 1013, N'Black', N'128 GB', N'12 GB', NULL, 102900.00, 6),
    (5026, 1013, N'Blue', N'256 GB', N'12 GB', NULL, 115250.00, 0),
    (5027, 1014, N'Black', N'128 GB', N'12 GB', NULL, 57800.00, 0),
    (5028, 1014, N'Blue', N'256 GB', N'12 GB', NULL, 64750.00, 6),
    (5029, 1015, N'Black', N'128 GB', N'12 GB', NULL, 12450.00, 12),
    (5030, 1015, N'Blue', N'256 GB', N'12 GB', NULL, 13950.00, 6),
    (5031, 1016, N'Black', N'128 GB', N'12 GB', NULL, 75250.00, 0),
    (5032, 1016, N'Blue', N'256 GB', N'12 GB', NULL, 84300.00, 8),
    (5033, 1017, N'Black', N'128 GB', N'12 GB', NULL, 34800.00, 15),
    (5034, 1017, N'Blue', N'256 GB', N'12 GB', NULL, 39000.00, 3),
    (5035, 1018, N'Black', N'128 GB', N'12 GB', NULL, 119950.00, 15),
    (5036, 1018, N'Blue', N'256 GB', N'12 GB', NULL, 134350.00, 6),
    (5037, 1019, N'Black', N'128 GB', N'12 GB', NULL, 13400.00, 1),
    (5038, 1019, N'Blue', N'256 GB', N'12 GB', NULL, 15000.00, 4),
    (5039, 1020, N'Black', N'128 GB', N'12 GB', NULL, 29350.00, 15),
    (5040, 1020, N'Blue', N'256 GB', N'12 GB', NULL, 32850.00, 15),
    (5041, 1021, N'Standard', N'512 GB SSD', N'8 GB', NULL, 88300.00, 1),
    (5042, 1021, N'Standard', N'512 GB SSD', N'16 GB', NULL, 90800.00, 2),
    (5043, 1022, N'Standard', N'512 GB SSD', N'8 GB', NULL, 101650.00, 2),
    (5044, 1022, N'Standard', N'512 GB SSD', N'16 GB', NULL, 104150.00, 2),
    (5045, 1023, N'Standard', N'512 GB SSD', N'8 GB', NULL, 39700.00, 0),
    (5046, 1023, N'Standard', N'512 GB SSD', N'16 GB', NULL, 42200.00, 7),
    (5047, 1024, N'Standard', N'512 GB SSD', N'8 GB', NULL, 91450.00, 2),
    (5048, 1024, N'Standard', N'512 GB SSD', N'16 GB', NULL, 93950.00, 2),
    (5049, 1025, N'Standard', N'512 GB SSD', N'8 GB', NULL, 19250.00, 2),
    (5050, 1025, N'Standard', N'512 GB SSD', N'16 GB', NULL, 21750.00, 0),
    (5051, 1026, N'Standard', N'512 GB SSD', N'8 GB', NULL, 77350.00, 2),
    (5052, 1026, N'Standard', N'512 GB SSD', N'16 GB', NULL, 79850.00, 4),
    (5053, 1027, N'Standard', N'512 GB SSD', N'8 GB', NULL, 98400.00, 10),
    (5054, 1027, N'Standard', N'512 GB SSD', N'16 GB', NULL, 100900.00, 1),
    (5055, 1028, N'Standard', N'512 GB SSD', N'8 GB', NULL, 57350.00, 0),
    (5056, 1028, N'Standard', N'512 GB SSD', N'16 GB', NULL, 59850.00, 10),
    (5057, 1029, N'Standard', N'512 GB SSD', N'8 GB', NULL, 143300.00, 4),
    (5058, 1029, N'Standard', N'512 GB SSD', N'16 GB', NULL, 145800.00, 0),
    (5059, 1030, N'Standard', N'512 GB SSD', N'8 GB', NULL, 96850.00, 7),
    (5060, 1030, N'Standard', N'512 GB SSD', N'16 GB', NULL, 99350.00, 10),
    (5061, 1031, N'Standard', N'512 GB SSD', N'8 GB', NULL, 35600.00, 4),
    (5062, 1031, N'Standard', N'512 GB SSD', N'16 GB', NULL, 38100.00, 10),
    (5063, 1032, N'Standard', N'512 GB SSD', N'8 GB', NULL, 138850.00, 7),
    (5064, 1032, N'Standard', N'512 GB SSD', N'16 GB', NULL, 141350.00, 4),
    (5065, 1033, N'Standard', N'512 GB SSD', N'8 GB', NULL, 41300.00, 2),
    (5066, 1033, N'Standard', N'512 GB SSD', N'16 GB', NULL, 43800.00, 1),
    (5067, 1034, N'Standard', N'512 GB SSD', N'8 GB', NULL, 103900.00, 1),
    (5068, 1034, N'Standard', N'512 GB SSD', N'16 GB', NULL, 106400.00, 0),
    (5069, 1035, N'Standard', N'512 GB SSD', N'8 GB', NULL, 124950.00, 7),
    (5070, 1035, N'Standard', N'512 GB SSD', N'16 GB', NULL, 127450.00, 2),
    (5071, 1036, N'Wi-Fi', N'128 GB', NULL, NULL, 69700.00, 2),
    (5072, 1036, N'Wi-Fi', N'256 GB', NULL, NULL, 71500.00, 2),
    (5073, 1037, N'Wi-Fi', N'128 GB', NULL, NULL, 10400.00, 5),
    (5074, 1037, N'Wi-Fi', N'256 GB', NULL, NULL, 12200.00, 0),
    (5075, 1038, N'Wi-Fi', N'128 GB', NULL, NULL, 60750.00, 2),
    (5076, 1038, N'Wi-Fi', N'256 GB', NULL, NULL, 62550.00, 2),
    (5077, 1039, N'Wi-Fi', N'128 GB', NULL, NULL, 58100.00, 5),
    (5078, 1039, N'Wi-Fi', N'256 GB', NULL, NULL, 59900.00, 5),
    (5079, 1040, N'Wi-Fi', N'128 GB', NULL, NULL, 12400.00, 0),
    (5080, 1040, N'Wi-Fi', N'256 GB', NULL, NULL, 14200.00, 8),
    (5081, 1041, N'Wi-Fi', N'128 GB', NULL, NULL, 56450.00, 1),
    (5082, 1041, N'Wi-Fi', N'256 GB', NULL, NULL, 58250.00, 1),
    (5083, 1042, N'Wi-Fi', N'128 GB', NULL, NULL, 48300.00, 2),
    (5084, 1042, N'Wi-Fi', N'256 GB', NULL, NULL, 50100.00, 8),
    (5085, 1043, N'Wi-Fi', N'128 GB', NULL, NULL, 19350.00, 2),
    (5086, 1043, N'Wi-Fi', N'256 GB', NULL, NULL, 21150.00, 0),
    (5087, 1044, N'Wi-Fi', N'128 GB', NULL, NULL, 63400.00, 5),
    (5088, 1044, N'Wi-Fi', N'256 GB', NULL, NULL, 65200.00, 8),
    (5089, 1045, N'Wi-Fi', N'128 GB', NULL, NULL, 37350.00, 5),
    (5090, 1045, N'Wi-Fi', N'256 GB', NULL, NULL, 39150.00, 1),
    (5091, 1046, N'Black', NULL, NULL, NULL, 13700.00, 5),
    (5092, 1046, N'White', NULL, NULL, NULL, 13700.00, 9),
    (5093, 1047, N'Black', NULL, NULL, NULL, 11200.00, 3),
    (5094, 1047, N'White', NULL, NULL, NULL, 11200.00, 14),
    (5095, 1048, N'Black', NULL, NULL, NULL, 5950.00, 3),
    (5096, 1048, N'Silver', NULL, NULL, NULL, 5950.00, 2),
    (5097, 1049, N'Black', NULL, NULL, NULL, 19850.00, 2),
    (5098, 1049, N'Silver', NULL, NULL, NULL, 19850.00, 5),
    (5099, 1050, N'Black', NULL, NULL, NULL, 1550.00, 9),
    (5100, 1050, N'Silver', NULL, NULL, NULL, 1550.00, 5),
    (5101, 1051, N'Black', NULL, NULL, NULL, 14000.00, 3),
    (5102, 1051, N'Silver', NULL, NULL, NULL, 14000.00, 0),
    (5103, 1052, N'Black', NULL, NULL, NULL, 21550.00, 2),
    (5104, 1052, N'Blue', NULL, NULL, NULL, 21550.00, 5),
    (5105, 1053, N'Black', NULL, NULL, NULL, 4800.00, 5),
    (5106, 1053, N'Blue', NULL, NULL, NULL, 4800.00, 1),
    (5107, 1054, N'Black', NULL, NULL, NULL, 15050.00, 2),
    (5108, 1054, N'White', NULL, NULL, NULL, 15050.00, 1),
    (5109, 1055, N'Black', NULL, NULL, NULL, 23950.00, 14),
    (5110, 1055, N'White', NULL, NULL, NULL, 23950.00, 1),
    (5111, 1056, N'Black', N'Standard', NULL, NULL, 18450.00, 2),
    (5112, 1056, N'White', N'Standard', NULL, NULL, 18450.00, 4),
    (5113, 1057, N'Black', N'Standard', NULL, NULL, 33550.00, 6),
    (5114, 1057, N'White', N'Standard', NULL, NULL, 33550.00, 0),
    (5115, 1058, N'Black', N'Standard', NULL, NULL, 29950.00, 1),
    (5116, 1058, N'White', N'Standard', NULL, NULL, 29950.00, 6),
    (5117, 1059, N'Black', N'Standard', NULL, NULL, 49700.00, 6),
    (5118, 1059, N'Silver', N'Standard', NULL, NULL, 49700.00, 1),
    (5119, 1060, N'Black', N'Standard', NULL, NULL, 26100.00, 4),
    (5120, 1060, N'Silver', N'Standard', NULL, NULL, 26100.00, 6),
    (5121, 1061, N'Black', N'Standard', NULL, NULL, 9700.00, 6),
    (5122, 1061, N'Silver', N'Standard', NULL, NULL, 9700.00, 4),
    (5123, 1062, N'Black', N'Standard', NULL, NULL, 26250.00, 2),
    (5124, 1062, N'Silver', N'Standard', NULL, NULL, 26250.00, 2),
    (5125, 1063, N'Black', N'Standard', NULL, NULL, 12150.00, 0),
    (5126, 1063, N'Blue', N'Standard', NULL, NULL, 12150.00, 4),
    (5127, 1064, N'Black', N'Standard', NULL, NULL, 20200.00, 2),
    (5128, 1064, N'Silver', N'Standard', NULL, NULL, 20200.00, 1),
    (5129, 1065, N'Black', N'Standard', NULL, NULL, 5200.00, 0),
    (5130, 1065, N'Silver', N'Standard', NULL, NULL, 5200.00, 6),
    (5131, 1066, N'Black', NULL, NULL, NULL, 6500.00, 0),
    (5132, 1066, N'White', NULL, NULL, NULL, 6500.00, 0),
    (5133, 1067, N'Black', NULL, NULL, NULL, 1450.00, 9),
    (5134, 1067, N'White', NULL, NULL, NULL, 1450.00, 2),
    (5135, 1068, N'Black', NULL, NULL, NULL, 6000.00, 14),
    (5136, 1068, N'White', NULL, NULL, NULL, 6000.00, 0),
    (5137, 1069, N'Black', NULL, NULL, NULL, 7500.00, 14),
    (5138, 1069, N'Gray', NULL, NULL, NULL, 7500.00, 14),
    (5139, 1070, N'Black', NULL, NULL, NULL, 9350.00, 3),
    (5140, 1070, N'Gray', NULL, NULL, NULL, 9350.00, 5),
    (5141, 1071, N'Black', NULL, NULL, NULL, 7900.00, 1),
    (5142, 1071, N'Blue', NULL, NULL, NULL, 7900.00, 14),
    (5143, 1072, N'Black', NULL, NULL, NULL, 6350.00, 14),
    (5144, 1072, N'Blue', NULL, NULL, NULL, 6350.00, 3),
    (5145, 1073, N'Black', NULL, NULL, NULL, 7650.00, 3),
    (5146, 1073, N'Blue', NULL, NULL, NULL, 7650.00, 0),
    (5147, 1074, N'Black', NULL, NULL, NULL, 7150.00, 0),
    (5148, 1074, N'Silver', NULL, NULL, NULL, 7150.00, 1),
    (5149, 1075, N'Black', NULL, NULL, NULL, 9250.00, 2),
    (5150, 1075, N'White', NULL, NULL, NULL, 9250.00, 2),
    (5151, 1076, N'Black', NULL, NULL, NULL, 9850.00, 5),
    (5152, 1076, N'White', NULL, NULL, NULL, 9850.00, 5),
    (5153, 1077, N'Black', NULL, NULL, NULL, 21450.00, 3),
    (5154, 1077, N'White', NULL, NULL, NULL, 21450.00, 3),
    (5155, 1078, N'Black', NULL, NULL, NULL, 23800.00, 5),
    (5156, 1079, N'Black', NULL, NULL, NULL, 19750.00, 2),
    (5157, 1080, N'Black', NULL, NULL, NULL, 2950.00, 9),
    (5158, 1081, N'Black', NULL, NULL, NULL, 21750.00, 0),
    (5159, 1082, N'Black', NULL, NULL, NULL, 16600.00, 14),
    (5160, 1082, N'Gray', NULL, NULL, NULL, 16600.00, 2),
    (5161, 1083, N'Black', NULL, NULL, NULL, 9050.00, 0),
    (5162, 1083, N'White', NULL, NULL, NULL, 9050.00, 2),
    (5163, 1084, N'Black', NULL, NULL, NULL, 4100.00, 14),
    (5164, 1084, N'Silver', NULL, NULL, NULL, 4100.00, 1),
    (5165, 1085, N'Black', NULL, NULL, NULL, 24100.00, 14),
    (5166, 1085, N'White', NULL, NULL, NULL, 24100.00, 2),
    (5167, 1086, N'Black', N'27-inch', NULL, NULL, 21650.00, 2),
    (5168, 1087, N'Black', N'27-inch', NULL, NULL, 14600.00, 4),
    (5169, 1088, N'Black', N'27-inch', NULL, NULL, 16850.00, 1),
    (5170, 1089, N'Black', N'27-inch', NULL, NULL, 23100.00, 1),
    (5171, 1090, N'Black', N'27-inch', NULL, NULL, 13300.00, 6),
    (5172, 1091, N'Black', N'27-inch', NULL, NULL, 11050.00, 2),
    (5173, 1092, N'Black', N'27-inch', NULL, NULL, 8550.00, 4),
    (5174, 1093, N'Black', N'27-inch', NULL, NULL, 24750.00, 4),
    (5175, 1094, N'Standard', N'1 TB', NULL, NULL, 14150.00, 6),
    (5176, 1094, N'Standard', N'2 TB', NULL, NULL, 16350.00, 1),
    (5177, 1095, N'Standard', N'1 TB', NULL, NULL, 12100.00, 1),
    (5178, 1095, N'Standard', N'2 TB', NULL, NULL, 14300.00, 1),
    (5179, 1096, N'Standard', N'1 TB', NULL, NULL, 10750.00, 2),
    (5180, 1096, N'Standard', N'2 TB', NULL, NULL, 12950.00, 3),
    (5181, 1097, N'Standard', N'1 TB', NULL, NULL, 14550.00, 2),
    (5182, 1097, N'Standard', N'2 TB', NULL, NULL, 16750.00, 3),
    (5183, 1098, N'Standard', N'128 GB', NULL, NULL, 1650.00, 1),
    (5184, 1098, N'Standard', N'256 GB', NULL, NULL, 3850.00, 1),
    (5185, 1099, N'Standard', N'1 TB', NULL, NULL, 16300.00, 1),
    (5186, 1099, N'Standard', N'2 TB', NULL, NULL, 18500.00, 1),
    (5187, 1100, N'Standard', N'1 TB', NULL, NULL, 7950.00, 2),
    (5188, 1100, N'Standard', N'2 TB', NULL, NULL, 10150.00, 6),
    (5189, 1101, N'Standard', N'128 GB', NULL, NULL, 13750.00, 6),
    (5190, 1101, N'Standard', N'256 GB', NULL, NULL, 15950.00, 1),
    (5191, 1102, N'White', NULL, NULL, NULL, 7200.00, 1),
    (5192, 1102, N'Black', NULL, NULL, NULL, 7200.00, 3),
    (5193, 1103, N'White', NULL, NULL, NULL, 6400.00, 1),
    (5194, 1103, N'Black', NULL, NULL, NULL, 6400.00, 2),
    (5195, 1104, N'White', NULL, NULL, NULL, 1350.00, 0),
    (5196, 1104, N'Black', NULL, NULL, NULL, 1350.00, 2),
    (5197, 1105, N'Black', NULL, NULL, NULL, 11450.00, 3),
    (5198, 1105, N'Gray', NULL, NULL, NULL, 11450.00, 0),
    (5199, 1106, N'White', NULL, NULL, NULL, 19700.00, 3),
    (5200, 1106, N'Black', NULL, NULL, NULL, 19700.00, 1),
    (5201, 1107, N'Black', NULL, NULL, NULL, 4750.00, 2),
    (5202, 1107, N'Blue', NULL, NULL, NULL, 4750.00, 0),
    (5203, 1108, N'Black', NULL, NULL, NULL, 7200.00, 14),
    (5204, 1108, N'Silver', NULL, NULL, NULL, 7200.00, 3);

    INSERT INTO dbo.ProductVariant
        (ProductID, SKU, Color, Storage, RAM, Size, Price, StockQuantity)
    SELECT
        p.ProductID,
        CONCAT(N'TW-', v.SeedVariantID),
        v.Color, v.Storage, v.RAM, v.Size, v.Price, v.StockQuantity
    FROM @VariantSeed v
    INNER JOIN @ProductSeed s ON s.SeedProductID = v.SeedProductID
    INNER JOIN dbo.Product p
        ON p.ProductName = s.ProductName
       AND p.CategoryID = (SELECT CategoryID FROM dbo.Category WHERE CategoryName = s.CategoryName)
       AND p.BrandID = (SELECT BrandID FROM dbo.Brand WHERE BrandName = s.BrandName)
    WHERE NOT EXISTS
    (
        SELECT 1 FROM dbo.ProductVariant pv
        WHERE pv.SKU = CONCAT(N'TW-', v.SeedVariantID)
    );

    COMMIT TRANSACTION;
    PRINT 'TechWorld catalog seed completed.';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;
GO

/* Verification: expected totals for a fresh catalog are 108 products and 204 variants. */
SELECT COUNT(*) AS TotalProducts FROM dbo.Product;
SELECT COUNT(*) AS TotalVariants FROM dbo.ProductVariant;

SELECT c.CategoryName, COUNT(p.ProductID) AS ProductCount
FROM dbo.Category c
LEFT JOIN dbo.Product p ON p.CategoryID = c.CategoryID
GROUP BY c.CategoryName
ORDER BY c.CategoryName;
GO