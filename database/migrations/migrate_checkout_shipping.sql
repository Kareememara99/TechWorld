/* TechWorld checkout and shipment ETA migration
   Safe to run repeatedly. Existing orders, shipments and tracking are preserved. */
USE TechWorldDB;
GO
IF COL_LENGTH('dbo.Shipment', 'EstimatedDeliveryDate') IS NULL
BEGIN
    ALTER TABLE dbo.Shipment ADD EstimatedDeliveryDate DATE NULL;
END;
GO
/* Allow many shipments to have no tracking number before courier assignment. */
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
PRINT 'TechWorld checkout and shipment migration completed.';
GO
