# RouteFuse Gemini CLI authentication boundary

- Case: `RF-CLI-003-GEMINI-AUTH-20261231`
- Evidence level: R2
- Gemini CLI: `0.74.1`
- Native headless request: reached the CLI and exited with code 1
- Native result: `This client is no longer supported for Gemini Code Assist for individuals`
- Native remediation: Google Cloud or Enterprise authentication with `GOOGLE_CLOUD_PROJECT` or `GOOGLE_CLOUD_PROJECT_ID`
- Current environment: no Cloud project variable and no `gcloud` executable
- RouteFuse code or credentials: unchanged

This closes the personal-account boundary honestly. A successful Gemini provider E2E requires a usable Cloud or Enterprise project and native authentication. No bypass or fake success was used.
