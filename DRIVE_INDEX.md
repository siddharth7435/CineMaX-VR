# DRIVE_INDEX — Google Drive Project Structure

> **Existing root folder:** `CINEMAX-VR-PROJECT`
>
> **URL:** https://drive.google.com/drive/folders/1q2ZnHkgSLivDK6JVn_wSE22nLVVtLzXJ
>
> **Folder ID:** `1q2ZnHkgSLivDK6JVn_wSE22nLVVtLzXJ`
>
> **Created:** 2026-12-10. Existing root; do not create another.
>
> **GitHub source of truth:** https://github.com/siddharth7435/CineMaX-VR

## Existing subfolders

| Folder | ID | URL | Purpose |
|---|---|---|---|
| `00_PROJECT_CONTROL` | `1lmn3obPaWxg03BeyfGt4BNf5hgRhd0Aw` | https://drive.google.com/drive/folders/1lmn3obPaWxg03BeyfGt4BNf5hgRhd0Aw | Master plan, roadmap, status, risks, changelog |
| `01_RESEARCH` | `1o5hACs5SyImE9U_ywAk-Ped_5n-81nHf` | https://drive.google.com/drive/folders/1o5hACs5SyImE9U_ywAk-Ped_5n-81nHf | Research and review reports |
| `02_ARCHITECTURE` | `1s2e_Qq5aCdt7OLssvb_sDg8n8lWVuoye` | https://drive.google.com/drive/folders/1s2e_Qq5aCdt7OLssvb_sDg8n8lWVuoye | Architecture, decisions, design and performance |
| `03_DESIGN` | `1anBTG9nHGO5ogfP48BCwifv-N23MQRDn` | https://drive.google.com/drive/folders/1anBTG9nHGO5ogfP48BCwifv-N23MQRDn | Design assets and mockups |
| `04_ANDROID_SOURCE` | `1o0PC4LiGW3OtbacMnsGJx97lBo44S0o6` | https://drive.google.com/drive/folders/1o0PC4LiGW3OtbacMnsGJx97lBo44S0o6 | Android source snapshots |
| `05_GRAPHICS` | `1BavbvHcXCqoMs31gu-IvotDQRyZktS1R` | https://drive.google.com/drive/folders/1BavbvHcXCqoMs31gu-IvotDQRyZktS1R | Graphics assets |
| `06_AUDIO` | `12u0Icgl81Etyg6Yt7tWKlC-qCNOKDNi_` | https://drive.google.com/drive/folders/12u0Icgl81Etyg6Yt7tWKlC-qCNOKDNi_ | Audio design and assets |
| `07_TESTING` | `1D3YO7MdYMB_xC7tX3bUpBMATxMNT8H33` | https://drive.google.com/drive/folders/1D3YO7MdYMB_xC7tX3bUpBMATxMNT8H33 | Test plans/results/device logs |
| `08_BUILDS` | `18CuK-XWBpGEVYNzLWJ0-0foBKUYaE5JJ` | https://drive.google.com/drive/folders/18CuK-XWBpGEVYNzLWJ0-0foBKUYaE5JJ | Actual builds and logs only |
| `09_RELEASES` | `1Ul3RsaIq5HoRp7-FpHfovks0KWeI7ek-` | https://drive.google.com/drive/folders/1Ul3RsaIq5HoRp7-FpHfovks0KWeI7ek- | Release artifacts |
| `10_BACKUPS` | `1IwhQgYlmJZ5NBMQ_5D3bJJLKcSmF4ymG` | https://drive.google.com/drive/folders/1IwhQgYlmJZ5NBMQ_5D3bJJLKcSmF4ymG | Backups |
| `11_REFERENCE_MATERIAL` | `14ZkjswznxZKj1KoQWxBUMHTCFNZ4KTaq` | https://drive.google.com/drive/folders/14ZkjswznxZKj1KoQWxBUMHTCFNZ4KTaq | Third-party references/licences |

## Prompt 01.1 documents — Drive links

New document uploads will be added here after upload IDs are returned and verified. GitHub links are included immediately for navigation. The source of truth remains the repository.

| Document | GitHub source | Drive copy |
|---|---|---|
| `AUDIO_PIPELINE_DESIGN.md` | [Open](https://github.com/siddharth7435/CineMaX-VR/blob/arena/a5076b0d-cinemax-vr/AUDIO_PIPELINE_DESIGN.md) | Pending upload |
| `HEAD_TRACKING_DESIGN.md` | [Open](https://github.com/siddharth7435/CineMaX-VR/blob/arena/a5076b0d-cinemax-vr/HEAD_TRACKING_DESIGN.md) | Pending upload |
| `BUILD_TOOLCHAIN.md` | [Open](https://github.com/siddharth7435/CineMaX-VR/blob/arena/a5076b0d-cinemax-vr/BUILD_TOOLCHAIN.md) | Pending upload |
| `PERFORMANCE_VALIDATION.md` | [Open](https://github.com/siddharth7435/CineMaX-VR/blob/arena/a5076b0d-cinemax-vr/PERFORMANCE_VALIDATION.md) | Pending upload |
| `CI_STRATEGY.md` | [Open](https://github.com/siddharth7435/CineMaX-VR/blob/arena/a5076b0d-cinemax-vr/CI_STRATEGY.md) | Pending upload |
| `PROMPT_01_1_REVIEW_REPORT.md` | [Open](https://github.com/siddharth7435/CineMaX-VR/blob/arena/a5076b0d-cinemax-vr/PROMPT_01_1_REVIEW_REPORT.md) | Pending upload |

## Existing Prompt 01 copies

Previously uploaded files have Drive document IDs in the retained project history; this Prompt 01.1 sync will update existing copies rather than create another project root. The revised index and updated source files will be uploaded to the existing root/subfolders. Any Drive file not returned by the connector will be reported as not verified instead of guessing an ID.

## Sync policy

- GitHub repository is authoritative for text/source and history.
- Drive mirrors the reviewed documents, assets, logs and actual build artifacts.
- Prompt 01.1 files go to the existing appropriate folders: control/report → `00_PROJECT_CONTROL`, research/report → `01_RESEARCH`, architecture/design/toolchain → `02_ARCHITECTURE`, audio design → `06_AUDIO`, validation strategy → `07_TESTING`.
- Update file contents in place where the existing document ID is known; upload only the six new docs. Verify each new or updated Drive file by listing/searching it after upload.
- Never claim an APK/build artifact exists unless an actual successful Gradle build produced it.
