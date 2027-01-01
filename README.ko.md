# duo-skills

[English](README.md)

**Claude와 Codex(GPT) 모델을 함께 쓰는** Claude Code 스킬 두 개입니다. Codex 모델은 직접 고를 수 있고, 기본값은 최신 Astra입니다.

| 스킬 | 이렇게 말하면 | 하는 일 |
|---|---|---|
| `idea-duo` | "codex랑 같이 아이디어 내줘" | 두 모델이 서로의 답을 보지 않고 아이디어를 냅니다. Claude가 비교해서 합치고, 고른 아이디어는 둘이 각자 반박합니다. |
| `research-duo` | "이 보조정리 astra한테 증명시켜줘" | Claude가 주도합니다. 할 일을 정확히 정하고, 어려운 부분을 Codex에 맡기고, 결과를 새 검사자에게 확인시키고, 실패하면 계획을 바꾸거나 멈춥니다. |

선택지를 넓힐 때는 `idea-duo`, 증명, 유도, 반례 찾기, 비판처럼 확인할 수 있는 어려운 일 하나를 풀 때는 `research-duo`를 쓰세요.

## 필요한 것

- Claude Code
- 로그인된 [Codex CLI](https://github.com/openai/codex) (`codex login`). 0.180.0에서 테스트했고, 이전 버전에는 필요한 옵션이 없을 수 있습니다.
- Python 3.8 이상, 추가 패키지 없음

Claude Code용 Codex 플러그인은 필요 없습니다. 두 스킬은 Codex CLI를 직접 실행합니다.

## 설치

```bash
npx skills add JihuLee/duo-skills -g
```

하나만 설치하려면 `--skill idea-duo` 또는 `--skill research-duo`를 붙이세요.

## idea-duo

```
/idea-duo 연구실 사람들이 실험 기록을 꾸준히 남기게 하는 방법, 새 도구 없이, 일주일에 10분 이내
```

어떤 주제든 됩니다. 시간, 비용, 도구, 이미 해본 것 같은 제약을 함께 적으세요. Codex는 보낸 내용만 보기 때문에, 제약을 적어야 현실적인 아이디어가 나옵니다.

1. **발산:** 두 모델이 같은 설명을 받고 따로 씁니다.
2. **수렴:** Claude가 한쪽만 낸 것, 둘 다 낸 것, 합치면 좋은 것, 추천 3개로 정리합니다.
3. **반박(선택):** 고른 아이디어를 두 모델이 각자 비판하고, 의견이 갈리는 지점을 보여줍니다.

따로 쓰게 하는 이유는 [LLM이 쓴 연구 제안서를 분석한 논문](https://arxiv.org/abs/2604.18005)에서 작성자의 독립성을 유지한 방식이 더 다양한 아이디어를 냈고, 평가된 품질 차이는 크지 않았기 때문입니다. 이 스킬 자체를 검증한 연구는 아닙니다.

## research-duo

```
/research-duo 증명해줘: 모든 정지시각 tau >= m에 대해 P(|S_tau/tau| >= t) <= 2 exp(-m t^2/2)
```

증명은 이렇게 진행됩니다.
1. Claude가 명제를 정확히 적고, 사용자가 확인합니다.
2. 먼저 반례를 찾아봅니다.
3. Codex가 가장 어려운 단계부터 증명하거나 반박하고, 빈틈을 표시합니다.
4. 명제와 증명만 받은 새 Claude가 모든 단계를 검사합니다.
5. 틀린 단계는 돌려보내 고칩니다. 그래도 안 되면 Claude가 접근을 한 번 바꾸고, 또 실패하면 어디서 막혔는지 알리고 멈춥니다.

**검사를 통과했다고 검증된 증명은 아닙니다.** 모든 결과에는 사용자가 직접 바꾸기 전까지 "Human check: not done"이 표시됩니다.

기본적으로 Claude는 맡기자고 제안한 뒤 허락을 기다립니다. 특정 프로젝트에서 알아서 맡기게 하려면 그 프로젝트의 `CLAUDE.md`에 이런 문구를 넣으세요.

```
따로 떼어낼 수 있는 증명, 유도, 반례 찾기는 묻지 말고 research-duo 스킬로 맡길 것. 작업당 Codex 호출은 최대 5번.
미공개 결과나 데이터가 들어가면 먼저 물어볼 것.
```

지침일 뿐이라 Claude가 맡길 때를 놓칠 수도 있습니다. 이름을 불러 요청하면 언제든 작동합니다.

앱에 내장된 오케스트레이터 모드와 똑같지는 않습니다. Claude Code는 대화 중에 GPT 모델로 바꿀 수 없어서, 맡길 때마다 Claude가 보낸 글만 담긴 별도 호출이 일어납니다.

## 나중에 이어서 하기

같은 Claude 세션이든 새 세션이든 "어제 하던 실험 기록 아이디어 이어서 하자"라고 말하면 됩니다. 필요한 내용은 모두 작업 폴더(`idea-duo/<날짜>-<주제>/` 또는 `research-duo/<날짜>-<주제>/`)에 있으니, 같은 폴더에서 Claude Code를 여세요. 중간에 Codex 한도가 끝났다면 끝나지 않은 호출만 다시 하고, 끝난 부분은 그대로 씁니다.

Codex는 호출 사이에 아무것도 기억하지 않고, 이 컴퓨터에 Codex 세션도 남기지 않습니다. 필요한 내용은 Claude가 매번 다시 보냅니다.

## Codex 모델 고르기

설정은 스킬마다 따로 저장됩니다. 필요하면 `idea-duo`를 `research-duo`로 바꿔 입력하세요.

| 하고 싶은 것 | 입력 |
|---|---|
| 현재 설정 보기 | `/idea-duo config` |
| 기본값 바꾸기 | `/idea-duo config --model sol-latest --effort high` |
| 한 번만 다른 모델 쓰기 | `/idea-duo --model gpt-6.2-astra <주제>` |
| 쓸 수 있는 모델 보기 | `/idea-duo models` |
| 처음 설정으로 되돌리기 | `/idea-duo config --reset` |

- `--model`에는 정확한 모델 이름, `<계열>-latest`(Codex 목록에서 그 계열의 최신 버전), `inherit`(Codex 설정의 모델)를 쓸 수 있습니다.
- 처음 기본값은 `astra-latest`와 Codex 설정의 추론 강도입니다. 계정 목록에 Astra가 없으면 먼저 다른 모델로 바꾸세요.
- Codex 목록에 없는 모델이나 강도는 거부하며, 다른 것으로 몰래 바꾸지 않습니다.
- 설정은 `~/.config/<스킬>/config.json`에 저장되고 Codex 자체 설정은 바꾸지 않습니다.

## Codex 한도 확인

`/idea-duo limits`(또는 `/research-duo limits`)를 입력하면 기간별 Codex 사용률과 초기화 시각을 보여줍니다. 모델을 부르지 않아 사용량이 들지 않습니다. 두 스킬은 Codex를 부르기 전에도 한도를 확인합니다. 다 썼다면 아무것도 보내지 않고 언제 풀리는지 알려줍니다.

Codex의 실험적 기능인 app server와 ChatGPT 로그인을 이용합니다. 한도를 읽을 수 없으면 확인 없이 그대로 진행합니다.

## 알아둘 점

- 보내는 내용은 본인의 Codex 로그인으로 OpenAI에 전송되며, Claude와 Codex 사용량이 모두 듭니다. 공개하고 싶지 않은 내용은 빼세요.
- Codex는 빈 임시 폴더에서 읽기 전용으로 실행되고, 호출할 때 끄지 않으면 웹 검색이 켜져 있습니다. 읽기 전용은 파일 수정을 막을 뿐, 다른 파일을 읽는 것까지 완전히 막지는 않습니다.
- 두 모델이 하나보다 낫다는 벤치마크는 없습니다. `research-duo` 절차를 작게 시험했을 때(참과 거짓인 교과서 수준 명제 하나씩) Codex와 Claude 단독의 결과는 같았습니다.
- 연구 아이디어라면 [novelty-gate](https://github.com/JihuLee/research-topic-skills) 같은 선행연구 확인을 거치세요.

## 개발

`scripts/codex_ask.py`는 각 스킬을 따로 설치할 수 있도록 두 스킬에 똑같이 들어 있습니다. 고칠 때는 둘을 함께 바꾸세요. 아래 명령은 아무것도 출력하지 않아야 합니다.

```bash
diff skills/idea-duo/scripts/codex_ask.py skills/research-duo/scripts/codex_ask.py
```

## 라이선스

MIT
