# MPM Prompt Regression Report

Run directory: `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/smoke`
Generated at: `2026-07-02 21:43:31`

## Summary

| # | Scene | Status | Prompt | JSON | Video | Final RGB | Notes |
|---:|---|---|---|---|---|---|---|
| 1 | `soft_ball_drop` | FAIL | a red soft elastic ball drops onto a rigid ground plane and bounces | `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/smoke/json/01_soft_ball_drop.json` | `` | `` | Generation or validation failed. |

## Detailed Logs

### 01. soft_ball_drop

Prompt: a red soft elastic ball drops onto a rigid ground plane and bounces

Status: FAIL

Raw JSON: `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/smoke/raw_json/01_soft_ball_drop.json`
Run JSON: `/mnt/hdd/gs_dev/genesis-world/test_results/prompt_regression/smoke/json/01_soft_ball_drop.json`
Video: ``
Final RGB: ``

Notes:

Generation or validation failed.

Generate stderr:

```text
3/envs/agsim/lib/python3.11/site-packages/openai/_client.py", line 478, in _send_request
    response = self._send_with_auth_retry(request, stream=stream, **kwargs)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/openai/_client.py", line 456, in _send_with_auth_retry
    response = super()._send_request(request, stream=stream, **kwargs)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/openai/_base_client.py", line 964, in _send_request
    return self._client.send(request, stream=stream, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/httpx/_client.py", line 914, in send
    response = self._send_handling_auth(
               ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/httpx/_client.py", line 942, in _send_handling_auth
    response = self._send_handling_redirects(
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/httpx/_client.py", line 979, in _send_handling_redirects
    response = self._send_single_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/httpx/_client.py", line 1014, in _send_single_request
    response = transport.handle_request(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/httpx/_transports/default.py", line 249, in handle_request
    with map_httpcore_exceptions():
  File "/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/contextlib.py", line 158, in __exit__
    self.gen.throw(typ, value, traceback)
  File "/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/httpx/_transports/default.py", line 118, in map_httpcore_exceptions
    raise mapped_exc(message) from exc
httpx.ConnectError: [Errno 1] Operation not permitted

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/mnt/hdd/gs_dev/genesis-world/examples/tutorials/mpm_json_generate.py", line 742, in <module>
    main()
  File "/mnt/hdd/gs_dev/genesis-world/examples/tutorials/mpm_json_generate.py", line 724, in main
    raw = generate_with_api(args.scene, model=args.model)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/mnt/hdd/gs_dev/genesis-world/examples/tutorials/mpm_json_generate.py", line 671, in generate_with_api
    return ask_json(build_user_prompt(scene_desc), system=load_system_prompt(), model=model)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/mnt/hdd/gs_dev/genesis-world/examples/tutorials/mpm_json_llm_client.py", line 15, in ask_json
    resp = client.chat.completions.create(
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/openai/_utils/_utils.py", line 298, in wrapper
    return func(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/openai/resources/chat/completions/completions.py", line 1251, in create
    return self._post(
           ^^^^^^^^^^^
  File "/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/openai/_base_client.py", line 1332, in post
    return cast(ResponseT, self.request(cast_to, opts, stream=stream, stream_cls=stream_cls))
                           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/mnt/hdd/gs_dev/anaconda3/envs/agsim/lib/python3.11/site-packages/openai/_base_client.py", line 1072, in request
    raise APIConnectionError(request=request) from err
openai.APIConnectionError: Connection error.

```
