# Translations of Power Llama

The texts of [Power Llama](https://github.com/power-llama/power-llama), an audio player, in other languages than
English. They can change without a new version of the program.

| Language | File | Read by someone who speaks it |
| --- | --- | --- |
| French | [`fr.ftl`](locales/fr.ftl) | yes |
| German | [`de.ftl`](locales/de.ftl) | **not yet** |
| Japanese | [`ja.ftl`](locales/ja.ftl) | **not yet** |
| Simplified Chinese | [`zh-Hans.ftl`](locales/zh-Hans.ftl) | **not yet** |
| Spanish | [`es.ftl`](locales/es.ftl) | **not yet** |

The languages that nobody has read yet were written with the help of an AI. If you speak one of them, reading it
is the best help: open an issue with what sounds wrong, or a pull request.

Traditional Chinese is not there. It is another file, `zh-Hant.ftl`: a system in traditional Chinese stays in
English rather than get the simplified one.

## Correct a text

Texts are in [Fluent](https://projectfluent.org): translate what follows each `=`, and leave the keys and what is
between `{ }`.

- Short: many texts are in menus and on buttons. `...` at the end means that a window follows.
- Those that start with `display-` are shown in the small display of the player: a few words.
- A setting has the same name everywhere.
- `{ $count -> [one] ... *[other] ... }` is for plurals. Use the
  [categories of your language](https://www.unicode.org/cldr/charts/latest/supplemental/language_plural_rules.html):
  there may be more of them, or only `other`.
- Names of programs are not translated.

To see the result, open the preferences of Power Llama, choose `Add a language...`, and copy the file in the folder
that opens. Then choose the language, again after each change.

## Add a language

Copy a file of `locales`, name it after the code of the language (`it.ftl`, `pt-BR.ftl`), and translate it from
the [English texts](https://github.com/power-llama/power-llama/tree/develop/locales/en): `main.ftl`, then
`countries.ftl`, in a single file. Add it to the table above, and say who read it.

## Check

[`check.py`](check.py) needs [uv](https://docs.astral.sh/uv/). It compares the files with the English texts, which
stay in the repository of the program: same keys, same variables. Texts that only the published version still uses
may stay.

```bash
./check.py --write
```

It also writes `languages.json`, which goes in the same commit. If you cannot run it, open the pull request anyway:
we do it.

## `languages.json`

The program reads it to know what to download. For each language: its code, its name, its file, its size in bytes
and its SHA-256. `version` is a number that grows by one with each change of the file.

## License

[MIT](LICENSE), like the program. What you send is under the same license.
