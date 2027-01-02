# 활동 이력

[English](ACTIVITY.md) · [日本語](ACTIVITY.ja.md) · [简体中文](ACTIVITY.zh.md)

- 2026-12-23: Git 인덱스 검사, 민감정보를 표시하지 않는 결과 보고, 다국어 문서를 포함한 첫 공개 버전. 로컬 단위 테스트 6개 통과.

- 2026-12-24 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) · 빈 줄 뒤 자격증명의 줄 번호 오류를 수정했습니다. 테스트 16개 통과 (LF, CRLF).

- 2026-12-25 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — 규칙별로 직전 일치 지점부터 줄바꿈을 세도록 개선했습니다. 테스트 21개가 통과했습니다.

- 2026-12-26 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — 셸 `export` 뒤의 따옴표로 감싼 인증값 할당을 탐지합니다. 테스트 22개 통과.

- 2026-12-27 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — UTF-8 BOM 뒤 첫 줄의 자격 증명 탐지 누락을 수정했습니다. 테스트 23개가 통과했습니다.

- 2026-12-28 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — CR·CRLF·LF 혼용 시 자격 증명 누락과 행 번호 오류를 수정했습니다. 테스트 24건 통과.

- 2026-12-29 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — v0.3.0: 커밋 범위 `--range A..B`·`A...B`와 `--all` 검사 모드를 추가하고, `--install-hook`·`--uninstall-hook` 커밋 전 훅을 넣었으며, 하위 폴더에서도 저장소 기준 상대 경로를 쓰도록 고쳤습니다. 테스트 34건 통과.

- 2026-12-31 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — 테스트용 임시 저장소에서 전역 Git 설정을 격리했습니다. 전역 훅으로 실패하던 9건이 통과했습니다. 31건 통과, 3건 건너뜀.

- 2027-01-01 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/release_scope.py) — HEAD 전체 검사 결과를 변경 경로로 잘못 표시하던 문제를 수정했습니다. unittest ✅ 31 · ⏭ 3 (Hypothesis)

- 2027-01-02 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — 하위 폴더에서 실행해도 기본 검사는 저장소 전체의 스테이지 파일을 확인합니다. 경로는 저장소 루트 기준입니다. unittest ✅ 32 · ⏭ 3 (Hypothesis)
