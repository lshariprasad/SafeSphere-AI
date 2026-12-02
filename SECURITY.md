# Security Policy

## Project scope

SafeSphere AI is a hackathon/prototype road-safety project. Its maps, reporting,
prediction and SOS demonstrations are not a certified emergency-response or
public-safety service. Do not rely on this project to request emergency help;
use the official emergency services available in your location.

## Reporting a vulnerability

- Do not publish exploit details, credentials, personal data or precise location
  records in a public issue or pull request.
- If GitHub private vulnerability reporting is enabled for this repository,
  use it to submit a report.
- Otherwise, contact the repository maintainer through an established private
  channel and include only the minimum information needed to reproduce the
  issue.
- Allow the maintainer reasonable time to investigate before public disclosure.

## Data and credentials

- Use synthetic or consented test data for development and demonstrations.
- Do not commit API keys, access tokens, passwords, private database exports,
  personal information, precise location histories or local `.env` files.
- If the application requires credentials, provide them through environment
  variables or an appropriate secret manager; never place them in source code,
  logs, screenshots or issue reports.
- Remove personal data from diagnostic logs and bug reports before sharing them.

## Supported scope

This policy covers the code and documentation currently maintained in this
repository. It does not imply production support, a security certification or
a guaranteed response time.
