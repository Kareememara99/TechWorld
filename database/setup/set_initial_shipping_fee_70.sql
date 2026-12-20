USE TechWorldDB;
GO
-- One-time initial setup: make every currently configured delivery area 70 EGP.
-- The admin can change any area later from Admin Dashboard > Delivery Areas & Shipping Fees.
UPDATE dbo.ShippingZone SET ShippingFee = 70;
GO
