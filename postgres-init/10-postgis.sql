-- We only need core PostGIS (geometry/geography types + spatial indexing).
-- The image's own init script also installs the TIGER geocoder and
-- topology extensions (for US census address lookups), which add dozens
-- of unrelated tables that clutter Alembic's autogenerate. This file
-- replaces the image's default init directory, so it's the only thing
-- that runs.
CREATE EXTENSION IF NOT EXISTS postgis;
