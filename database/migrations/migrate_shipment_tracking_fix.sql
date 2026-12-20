/* TechWorld: allow multiple shipments without tracking numbers and allow cancellation status.
   Run once against TechWorldDB. Existing shipment rows and tracking numbers are preserved. */
SET XACT_ABORT ON;
BEGIN TRANSACTION;

IF EXISTS (
    SELECT 1 FROM sys.key_constraints
    WHERE [name] = N'UQ_Shipment_TrackingNumber'
      AND parent_object_id = OBJECT_ID(N'dbo.Shipment')
)
    ALTER TABLE dbo.Shipment DROP CONSTRAINT UQ_Shipment_TrackingNumber;

IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE [name] = N'UX_Shipment_TrackingNumber_NotNull'
      AND object_id = OBJECT_ID(N'dbo.Shipment')
)
    CREATE UNIQUE INDEX UX_Shipment_TrackingNumber_NotNull
        ON dbo.Shipment(TrackingNumber)
        WHERE TrackingNumber IS NOT NULL;

IF EXISTS (
    SELECT 1 FROM sys.check_constraints
    WHERE [name] = N'CK_Shipment_Status'
      AND parent_object_id = OBJECT_ID(N'dbo.Shipment')
)
    ALTER TABLE dbo.Shipment DROP CONSTRAINT CK_Shipment_Status;

ALTER TABLE dbo.Shipment WITH CHECK ADD CONSTRAINT CK_Shipment_Status
    CHECK (ShipmentStatus IN ('Preparing','Shipped','In Transit','Out for Delivery','Delivered','Failed','Returned','Cancelled'));

COMMIT TRANSACTION;
GO
