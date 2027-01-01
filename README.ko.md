# idea-duo

[English](README.md)

**Claude와 Codex(GPT) 모델이 서로의 답을 보지 않고 동시에 아이디어를 낸 뒤**, 두 목록을 비교하고 합쳐 주는 Claude Code 스킬입니다. Codex 모델은 직접 고를 수 있습니다.

1. **발산:** 두 모델이 같은 설명을 받고 따로 아이디어를 씁니다.
2. **수렴:** Claude가 한쪽만 낸 것, 둘 다 낸 것, 합치면 좋은 것, 추천 3개로 정리합니다.
3. **반박(선택):** 고른 아이디어를 두 모델이 각자 비판하고, 의견이 갈리는 지점만 보여줍니다.

따로 쓰게 하는 이유는 [LLM이 쓴 연구 제안서를 분석한 논문](https://arxiv.org/abs/2604.18005)에서 작성자의 독립성을 유지한 방식이 더 다양한 아이디어를 냈고, 평가된 품질 차이는 크지 않았기 때문입니다. 이 스킬 자체를 검증한 연구는 아니며, 별도 벤치마크도 없습니다.

## 필요한 것

- Claude Code
- 로그인된 [Codex CLI](https://github.com/openai/codex) (`codex login`). 0.180.0에서 테스트했고, 이전 버전에는 필요한 옵션이 없을 수 있습니다.
- Python 3.8 이상, 추가 패키지 없음

## 설치

```bash
npx skills add JihuLee/idea-duo -g
```

## 사용

```
/idea-duo 작은 의료 데이터셋에서 라벨 노이즈를 찾는 방법, GPU 1장, 2주
```

"codex랑 같이 아이디어 내줘"라고 말해도 됩니다. 결과는 작업 폴더의 `idea-duo/<날짜>-<주제>/`에 저장됩니다.

## Codex 모델 고르기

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
- 설정은 `~/.config/idea-duo/config.json`에 저장되고 Codex 자체 설정은 바꾸지 않습니다.

## 알아둘 점

- 작성한 설명은 본인의 Codex 로그인으로 OpenAI에 전송되며, Claude와 Codex 사용량이 모두 듭니다.
- Codex는 빈 임시 폴더에서 읽기 전용으로 실행되고 웹 검색이 켜져 있습니다. 읽기 전용은 파일 수정을 막을 뿐, 다른 파일을 읽는 것까지 완전히 막지는 않습니다.
- 새로움에 대한 두 모델의 주장은 검증되지 않은 것입니다. 연구 아이디어라면 [novelty-gate](https://github.com/JihuLee/research-topic-skills) 같은 선행연구 확인을 거치세요.

## 라이선스

MIT
