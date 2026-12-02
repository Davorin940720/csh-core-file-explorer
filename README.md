![CSH Core logo](logo.png)

# Cawood File Explorer

Admin-only Home Assistant panel for browsing and managing files in the Home Assistant configuration directory.

## Installation

**Home Assistant 2026.11 and later:** Go to **Settings → Marketplace → Add from link**, enter this repository URL, and install the integration. Follow the setup flow.

**Earlier Home Assistant versions:** Add this repository to HACS as a custom repository with type **Integration**, install it, restart Home Assistant, then add **Cawood File Explorer** from **Settings → Devices & services → Add integration**.

The panel is restricted to Home Assistant administrators. File reads and writes are limited to 8 MiB per operation and paths are confined to the Home Assistant configuration directory.

## Support

[Report an issue](https://github.com/Davorin940720/csh-core-file-explorer/issues).
