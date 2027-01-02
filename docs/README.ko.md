# Release Scope

[English](../README.md) · [日本語](README.ja.md) · [简体中文](README.zh.md)

[![GitHub stars](https://img.shields.io/github/stars/lsszz2100/release-scope?style=social)](https://github.com/lsszz2100/release-scope/stargazers)

Git 공개 전 검사 도구입니다. 커밋 예정인 인덱스의 실제 파일을 읽어 비밀키 패턴, 민감 파일명, 수동 검토가 필요한 파일을 보고합니다. 외부 의존성이 없으며 탐지한 키 값은 출력하지 않습니다.

```sh
pipx install git+https://github.com/lsszz2100/release-scope
git add README.md
release-scope --json
```

개인정보도 검사합니다. 주민등록번호와 중국·대만·일본·미국 신분 번호, 카드 번호, 한국·일본·중국 휴대폰 번호, PC 사용자 폴더 경로를 찾습니다. 검증 숫자, 생년월일, 주변 단어를 확인해 오탐을 줄입니다. 이메일 주소는 `--emails`를 붙일 때만 검사합니다. 사람 이름과 집 주소는 찾지 못합니다.

종료 코드 0은 탐지 없음, 1은 검토 필요, 2는 실행 오류입니다. 과거 커밋·의존성 검사 및 코드 리뷰를 함께 진행해야 합니다.

## 검사 대상

| 명령 | 범위 |
| --- | --- |
| `release-scope` | 스테이징한 스냅샷 — 다음 커밋에 들어갈 내용 |
| `release-scope --range origin/main..HEAD` | 커밋 범위에서 바뀐 파일을 끝 커밋의 트리에서 읽어 검사 — 곧 병합할 브랜치·풀 리퀘스트 |
| `release-scope --all` | `HEAD`가 추적하는 모든 파일 — 비공개 저장소를 공개로 바꾸기 전에 한 번 실행 |

`--range`는 `A..B`(두 끝 비교)와 `A...B`(공통 조상 기준)를 받습니다. 삭제된 경로는 모든 모드에서 건너뛰고 추가·복사·수정·이름 변경·타입 변경 경로를 검사합니다.

### 커밋 전 훅

```sh
release-scope --install-hook      # .git/hooks/pre-commit을 쓰고 실행 권한 부여
release-scope --uninstall-hook    # 이 도구가 설치한 훅만 제거
```

훅은 스테이징한 스냅샷에 `release-scope`를 실행해 탐지가 있으면 커밋을 막습니다(종료 코드 1). release-scope가 설치하지 않은 `pre-commit` 훅은 건드리지 않고 종료 코드 2로 끝납니다. `--force`를 붙이면 기존 훅을 `pre-commit.pre-release-scope`로 보관한 뒤 새 훅을 설치합니다.

[변경 이력](../CHANGELOG.md)

[Release Ready Kit · Git 스테이징 실습하기](kit.md)

## 스테이징한 파일의 줄 번호 확인 (main)

```sh
pipx install git+https://github.com/lsszz2100/release-scope@main
mkdir scope-demo && cd scope-demo && git init -q
printf 'header\n\n  password = "%s"\n' synthetic > sample.txt
git add sample.txt
release-scope --json
```

`literal-credential` → `sample.txt` · `"line": 3` · `exit 1`

같은 행을 추가하고 다시 스테이징하면 3행과 4행이 표시됩니다.

```sh
last=$(tail -n 1 sample.txt)
echo "$last" >> sample.txt
git add sample.txt
release-scope --json
```

### Shell · `export`

임시 저장소에서 최신 main 버전으로 실행하면 1행에서 한 건을 찾고 종료 코드 1을 반환합니다.

```sh
printf 'export API_KEY="%012d"\n' 0 > sample.sh
git add sample.sh
release-scope --json
```

### UTF-8 BOM · main

main에서 설치한 CLI로 임시 Git 저장소에서 실행하세요. 1행에서 한 건을 탐지하고 종료 코드 1을 반환합니다.

```sh
printf '\357\273\277password="%012d"\n' 0 > sample.ini
git add sample.ini
release-scope --json
```

### CR / CRLF / LF · main

가상 환경에서 main 소스를 `python3 -m pip install .`로 설치한 뒤 빈 Git 저장소에서 실행하세요. 2행과 4행이 표시되고 종료 코드는 1입니다.

```sh
printf 'header\rpassword="%012d"\r\n\npassword="%012d"\n' 0 0 > sample.ini
git add sample.ini
release-scope --json
```

테스트용 임시 저장소에서 전역 Git 설정을 격리했습니다. 전역 훅으로 실패하던 9건이 통과했습니다.

```sh
python3 -m unittest discover -s tests
```

## Git index / HEAD

소스 저장소에서 스테이징한 파일이 없으면 첫 명령은 0개, 두 번째는 HEAD에서 추적하는 경로 전체를 검사합니다.

~~~sh
python3 release_scope.py
python3 release_scope.py --all
~~~

### 스테이지 파일 (main)

하위 폴더에서 실행해도 기본 검사는 저장소 전체의 스테이지 파일을 확인합니다. 경로는 저장소 루트 기준입니다.

```sh
python3 "$(git rev-parse --show-toplevel)/release_scope.py"
```

⭐ Release Scope가 공개 전에 실수를 막아 주었다면 저장소에 [Star](https://github.com/lsszz2100/release-scope/stargazers)를 눌러 주세요. 이슈와 아이디어는 언제나 환영합니다.
