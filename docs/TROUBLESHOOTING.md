# Troubleshooting

| Symptom | What to do |
| --- | --- |
| Standby never connects | Start the CE program first; check the data cable and adapter; close TI Connect CE. Run `./start.command --list`. |
| Port listed as unrecognized | Confirm it is your calculator, then pass the exact `--port /dev/cu.usbmodem...` shown. No unknown port is opened automatically. |
| Multiple calculators | Choose `--serial-number` from `--list`, or an exact `--port`. |
| A different calculator will not connect | The session is pinned to its first calculator. Stop and restart to switch; its RAM conversation will clear. |
| USB port unavailable | Close the old bridge and TI Connect CE, then disconnect/reconnect. Standby will retry. |
| HTTP 401 | Run `./save-key.command` and enter the complete secret key. If the log says environment key, run `unset OPENAI_API_KEY` to use Keychain. |
| HTTP 403 / 404 | Check API project permissions and choose an accessible model using `--model`. |
| HTTP 400 | Check model settings. Try `--reasoning auto` for a model that does not support reasoning effort. |
| HTTP 429 | Review API quota, billing and rate limits. Wait before retrying. A ChatGPT subscription is separate. |
| Network error / timeout | Check the Mac's internet and Python certificate setup. The request is not automatically retried. A timed-out request may still have incurred API usage. |
| API returned no answer | Try a shorter question or a larger `--max-output-tokens` value; reasoning shares that limit. |
| Asked for key each time | Run `./save-key.command`; unlock login Keychain if necessary. A session-only key is not saved automatically. |
| Bad token during transfer | Use Calculator Explorer to send the compiled file, not the TI-BASIC Program Editor. |
| ERR:INVALID at launch | Check OS/launcher compatibility; compiled CE programs may need a community launcher. |
| ERR:MEMORY | Back up first, then archive unused variables/programs to free RAM. Do not reset or delete everything. Check matching CE libraries. |
| Missing cedev-config | Add your installed `CEdev/bin` directory to PATH; see SETUP.md. |
| Long answer / cut-off text | Answers are limited to 1440 ASCII characters and paged. Request a shorter answer or break the question into parts. |
| Waiting after a bridge restart | Retry the question. If using the older CGPTMAC binary, exit/relaunch it. In-flight prompts are not replayed automatically. |

Never post API keys, terminal environment dumps, Keychain output, or private
question text in GitHub issues. Provide model/OS versions, the error category,
whether echo works, and a harmless reproduction instead.
