# Contributing · 参与改进

Bring a reproducible failure, a small proposed change and a way to check it. Please use original synthetic inputs. Do not attach books, private conversations, account details, logs with absolute paths or screenshots containing personal information.

| Where a change belongs | Acceptance criterion |
|---|---|
| Workflow | Changes a real decision across books. Test a counterexample too. |
| Preference | Changes the reader's desired result without weakening scope or verification. |
| Helper | Handles a repeatable operation more reliably than instructions alone. |
| Evaluation | Demonstrates an observable difference with a minimal example. |

## 维护约定

- 修改发生问题的那一步。单书参数、设备差异和一次猜测留在任务记录；能复现的条件写入相应步骤。过时做法可移除。提交说明写清观察、推断和覆盖范围。
- 工作流版本写在 SKILL.md。配置版号独立；同版不得重新解释字段或强制增加必填项。破坏性变化须提供转换示例、旧配置测试与迁移说明。默认值的改变单列说明，不自动改写用户文件。
- 手工审校规则用 [行为样例](evals/README.md) 比较旧版与新版、默认与替代配置。脚本改动运行 `python3 -B -m unittest discover -s tests -v`。新增工具明确输入、输出、失败信号与不具备该工具时的处理方式。
- 只提交源文件和自造测试。检查暂存文件、差异、提交署名和历史。公开讨论中不粘贴原始诊断输出，因为书内文件名也可能包含私人信息。
