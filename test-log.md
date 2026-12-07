# Test log

Automated offline unit tests were run against the Pandas validation, metric, and placeholder utility functions. Groq network calls and Streamlit browser interactions require a configured API key and are not part of these offline unit tests.

```text
Spreadsheet runtime warmup failed during python startup
Traceback (most recent call last):
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/patches/warm_spreadsheet_runtime_on_startup.py", line 26, in warm_spreadsheet_runtime_on_startup
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/spreadsheet_warmup.py", line 785, in warm_spreadsheet_runtime
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/spreadsheet_warmup.py", line 718, in _warm_feature_flows
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/spreadsheet_warmup.py", line 509, in _warm_drawing_and_image_flows
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/generated/interface/models.py", line 32861, in bring_to_front
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/rpc/remote.py", line 764, in __call__
  File "/tmp/tmp.QlpUkOUI9D/artifact_tool_v2-2.8.66/artifact_tool/rpc/client.py", line 175, in call
artifact_tool.rpc.client.RemoteError: Element ordering requires an owning element collection.
test_empty_file (test_utils.ProjectTests.test_empty_file) ... ok
test_event_attendance_rate (test_utils.ProjectTests.test_event_attendance_rate) ... ok
test_feedback_out_of_range (test_utils.ProjectTests.test_feedback_out_of_range) ... ok
test_invalid_attendance (test_utils.ProjectTests.test_invalid_attendance) ... ok
test_invalid_year (test_utils.ProjectTests.test_invalid_year) ... ok
test_missing_column (test_utils.ProjectTests.test_missing_column) ... ok
test_one_registration_department (test_utils.ProjectTests.test_one_registration_department) ... ok
test_placeholder_replacement_and_check (test_utils.ProjectTests.test_placeholder_replacement_and_check) ... ok
test_unknown_placeholder_detected (test_utils.ProjectTests.test_unknown_placeholder_detected) ... ok
test_valid_file (test_utils.ProjectTests.test_valid_file) ... ok
test_zero_attendance_event (test_utils.ProjectTests.test_zero_attendance_event) ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.025s

OK

Exit code: 0
```
