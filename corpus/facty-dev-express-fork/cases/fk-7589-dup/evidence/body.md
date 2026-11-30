## Summary

Fixes incorrect subdomain parsing for bracketed IPv4-mapped IPv6 addresses, such as `[::ffff:192.168.1.10]`.

The `req.subdomains` getter now removes the surrounding brackets before checking whether the hostname is an IP address, while preserving the original hostname in the result.

## Tests

- Added a regression test for IPv4-mapped IPv6 addresses with `subdomain offset` set to `0`.
- Verified all 12 tests in `test/req.subdomains.js`.
- Verified the full Express test suite locally.
