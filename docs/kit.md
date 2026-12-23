# Release Ready Kit · Git staging lab

**What would your next commit contain?** Try this in a new disposable directory with Git and a POSIX shell. Use only the sample values below.

```sh
git init -q
echo mode=debug > settings.txt
git add -f settings.txt
echo mode=production > settings.txt
git show :settings.txt
cat settings.txt
```

The index still says `mode=debug`. Run `git add settings.txt` and check again with `git show :settings.txt`. This time both copies agree.

## 한국어 실습

비어 있는 새 실습 폴더에서 위 명령을 실행하세요. 파일을 저장하면 화면에는 production이 보이지만 다음 커밋에는 debug가 들어갑니다. 다시 `git add settings.txt`를 실행하고 `git show :settings.txt`로 확인해 보세요.

## Full kit · 전체 구성

The optional English and Korean kit includes a self-checking Python lab, printable guides, a release checklist and a review record. Release Scope itself stays free under MIT.

한국어·영어 인쇄용 안내서, 자동 채점 실습, 배포 점검표와 검토 기록 양식을 묶었습니다. 도구는 MIT 라이선스로 무료입니다.

**Planned price USD 9 · 국내 예정가 12,000원**. Sales are not open. 판매 준비 중입니다.

[Share a use case · 사용 목적 남기기](https://github.com/lsszz2100/release-scope/issues/new?title=Release+Ready+Kit+feedback)

Issues are public. Please omit contact details, code and credentials. 공개 게시판이므로 연락처, 코드, 인증 정보를 적지 마세요.
