# Ebook to Chinese Skill

**A portable AI skill for translating books into Chinese, reviewing existing Chinese translations against the original, and producing Chinese EPUBs.**

[中文使用说明](README.zh-CN.md) · [Agent entry](skills/ebook-to-chinese/SKILL.md) · [MIT](LICENSE)

Start with a foreign-language book or an existing Chinese edition. The skill guides an agent through comparing editions, checking for mistranslations and omissions, annotating or revising the text, and preparing a readable EPUB. You can also request a single check, such as inspecting a scanned page or testing an EPUB’s internal links.

The target language is always Chinese. Source languages depend on the agent and its tools. Reader preferences live in a replaceable configuration file, so the workflow can evolve without overwriting personal choices.

## Try it

Open this repository in an agent with file access and paste the following request.

> Read [SKILL.md](skills/ebook-to-chinese/SKILL.md) and the relevant references. Compare “Solo dos barcos regresaron” with “所有船都回来了”. Use the default preferences to correct only the mistranslation. Show the result in Chinese and explain the change.

A good result keeps the number and the restriction, for example “只有两艘船回来了。” Try the same material with the [alternative preferences](skills/ebook-to-chinese/assets/alternative.json) and request an annotated edition instead.

For a skill-capable host, copy the entire [ebook-to-chinese](skills/ebook-to-chinese/) directory into its supported skill location. For a different host, point the agent directly at `SKILL.md` and make the linked files available. Reading a repository URL alone does not grant file access or execution privileges.

## What travels with the skill

| Task | Guidance |
|---|---|
| Select sources and reconstruct scanned pages | [Editions, recognition and layout](skills/ebook-to-chinese/references/source.md) |
| Translate, compare, annotate or polish | [Editorial decisions](skills/ebook-to-chinese/references/edit.md) |
| Resume a review without losing its scope | [Coverage records](skills/ebook-to-chinese/references/coverage.md) |
| Prepare or inspect a Chinese EPUB | [Packaging and reading checks](skills/ebook-to-chinese/references/epub.md) |

The agent supplies language judgment and calls available tools. Three optional Python 3.9+ helpers use only the standard library. They validate preferences, compare review records to a scope and inspect EPUB internals. OCR engines, renderers, books, model weights and hosted services are not bundled.

## Change the reading preferences

Copy the [default configuration](skills/ebook-to-chinese/assets/default.json) **outside the repository**, edit it using the [field guide](skills/ebook-to-chinese/references/preferences.md), and tell the agent its location. A valid external file replaces the default in full. One-off instructions stay local to the task. No credentials or personal identifiers are needed.

```sh
python3 -B skills/ebook-to-chinese/scripts/preferences.py
python3 -B skills/ebook-to-chinese/scripts/preferences.py skills/ebook-to-chinese/assets/alternative.json
python3 -B -m unittest discover -s tests -v
```

## Rights and privacy

The [MIT license](LICENSE) covers this repository's code, instructions and examples. It grants no rights to source books, published translations, artwork, fonts or other materials you supply. Check your permissions before sharing a translation or a modified ebook. External tools and models have their own terms.

Use synthetic data when reporting bugs. Keep books, private settings, device screenshots and review logs out of public issues and commits. See [contributing](CONTRIBUTING.md), [behavioral evaluations](evals/README.md) and [release notes](CHANGELOG.md).
