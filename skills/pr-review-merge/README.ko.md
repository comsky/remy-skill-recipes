# PR Review → Merge (PR 리뷰 → 머지)

열린 GitHub PR 을 하나씩 리뷰부터 머지까지 진행합니다. PR 마다 head 를
[`pr-review-ste --fix`](../pr-review-ste/) 로 리뷰해 P3 지적만 남을 때까지 고치고,
정해진 조건을 모두 갖추면 머지합니다.

이 스킬은:

- 받은 순서대로 PR 을 처리. PR 번호가 없으면 이 세션이 만든 PR(없으면 현재 브랜치의 PR)을 골라 먼저 확인받음
- P0–P2 가 남으면 리뷰 → 수정을 반복하고, 3회차에도 남으면 멈춤
- head 를 리뷰했고, P0–P2 가 없고, P3 마다 결과를 게시했고, 열린 스레드가 없고, required CI 가 통과했을 때만 `--match-head-commit` 으로 머지
- 사용자가 지정한 체크만 예외로 둠
- `--no-wait-ci` 를 주면 대기 중인 체크를 기다리지 않음. 이미 실패한 체크가 있으면 그대로 머지하지 않고, `--admin` 은 대기 중인 필수 체크만이 머지를 막을 때 쓰며, 체크 결과는 마지막에 한 번 확인해 보고
- 머지할 때마다 다음 PR 에 base 브랜치를 병합하고, PR 파일이 바뀌었으면 그 파일만 다시 리뷰(`pr-review-ste --since`)
- 초안이 되거나 닫힌 PR 은 건너뛰고, 제품 결정·무관한 CI 실패·필요한 승인에서는 멈춤
- PR 이 모두 머지될 때까지 세션을 붙잡아 둠: Stop hook(`scripts/merge_gate.py`)이 GitHub 상태를 확인해 일찍 멈추려는 것을 막으므로 goal 을 따로 입력할 필요가 없음

---

## 왜 필요한가

"P3 만 남을 때까지 리뷰하고 머지"라는 목표는 그대로 쓰면 끝나지 않습니다.
P3 를 고치면 head 가 바뀌고, base 브랜치를 병합하면 또 바뀌고, 지적이 0건인
리뷰에는 고칠 것이 없습니다. 이 스킬은 머지 조건을 GitHub 에서 확인할 수 있는
상태로 정해 반복이 끝나게 하고, 실행 결과를 나중에 확인할 수 있게 합니다.

---

## 절차

1. **리뷰** — 현재 head 에 `pr-review-ste --fix`
2. **반복** — P0–P2 가 나왔거나 고쳤으면 1로 (최대 3회)
3. **머지** — head 가 머지 조건을 모두 갖췄을 때만
4. **다음 PR** — base 브랜치 병합, 충돌 해결, push. PR 파일이 바뀌었으면 그 파일만 다시 리뷰(`--since`)

---

## 사용법

```text
/pr-review-merge 5513 5514 5515
/pr-review-merge
/pr-review-merge 5513 5514, SonarCloud는 무시해
/pr-review-merge --no-wait-ci 5513 5514
```

`--no-wait-ci` 는 시간을 아끼는 대신 안전을 일부 포기합니다. 기다렸다면 체크가
걸러냈을 변경이 base 브랜치에 들어갈 수 있습니다.

---

## 파일

| 파일 | 용도 |
| --- | --- |
| [SKILL.md](SKILL.md) | 절차, 머지 조건, 가드레일, 예시 |
| [scripts/merge_gate.py](scripts/merge_gate.py) | Stop hook 게이트: PR 이 머지될 때까지 멈춤을 막음. `init`, `stop`, `status` |

---

## 메타데이터

- **유형:** Execution
- **분류:** review
- **성숙도:** draft
- **의존:** [pr-review-ste](../pr-review-ste/)
