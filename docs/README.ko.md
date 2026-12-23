# Release Scope

[English](../README.md) · [日本語](README.ja.md) · [简体中文](README.zh.md)

Git 공개 전 검사 도구입니다. 커밋 예정인 인덱스의 실제 파일을 읽어 비밀키 패턴, 민감 파일명, 수동 검토가 필요한 파일을 보고합니다. 외부 의존성이 없으며 탐지한 키 값은 출력하지 않습니다.

```sh
git add README.md
python /path/to/release-scope/release_scope.py --json
```

종료 코드 0은 탐지 없음, 1은 검토 필요, 2는 실행 오류입니다. 개인정보·과거 커밋·의존성 검사 및 코드 리뷰를 함께 진행해야 합니다.

[변경 이력](../CHANGELOG.md)
