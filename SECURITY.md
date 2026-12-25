# Security policy

Please **do not** open a public issue for security problems.

Report vulnerabilities privately through GitHub: go to the **Security** tab of this repository and choose **Report a vulnerability**. We aim to reply within 3 working days.

Security fixes go into the latest release. Upgrade with `pipx upgrade deprecify` or
`uv tool upgrade deprecify`.

## What Deprecify downloads

`deprecify audit` and the dashboard download a list of known security problems once a day, from a
release of this repository. The request says nothing about you or your code, and the file is only used
when its SHA-256 is right. The [guide](docs/GUIDE.md#security-problems) says how to turn it off.
