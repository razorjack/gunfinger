# 1502. Selecting sources without local Git history

[Plan](1500-research-packages.md), [reader change](1501-reader-sources.md)
and [commands](../session-228-checklist.md#source-and-site-checks).
Each row gives local commit, whole Git tree and SHA-256 of the exported
`contents.json`, in that order. Public references are **unassigned for
all four**. No fixture commits were needed. The disposable HEADs from
223 identify those test repositories alone.

- Original v2, 232 files
  `fdc117ce125a8c5d907a4333ccdfe8e9a039b95f`
  `852600c5457927e4baeabd1d3f8fde0eb6b4ee22`
  `a803dfc9d9d794a2cd635f954c65d8f944cab628b797f37a0598f52ca9a5eaed`
- First corrected v3, 232 files
  `35ba5311ad1c7884cefc6e65537514099ace20f5`
  `97a9dd9b23ab41ed9678b675c913438342d488e2`
  `08fa979c4126c8e2af7b2c55b0a1dea94912d4b77b789d18157fff8c3da9d417`
- Current v3 and reader, 233 and 41 files
  `ab21f06d623988c878e6eda185a9f25d304195b5`
  `a24c7e070fb4073a39decdd9e1d215f819ebfde1`
  `a68409f585058a42ceef353283b917a5be768ad5bf8bf9c23951b51ecb740998`
  `9d7394e904fec237ebe0ff3096d7b9316f6437d07bdc7f708f021deb45326439`

The manifests bind roles, paths, executable flags and file hashes.
All retained runner inputs matched 223 apart from the Git lookup.
Its older current source is `4306e1ad886ce921dbf51f74f88809c3a1a0160f`.
The original pins remain in [window_package.py](../../scripts/analysis/window_package.py).
Wrong roles, missing module and absent aggregate failed as expected.

After any history change, independently authenticate the verifier
and map each public revision to the matching role and manifest.
If content changes, record the differences and repeat the rehearsal
on those bytes before giving readers a new pin. Check the source
literals, rights, embedded resources and dependencies of the actual
distribution. A matching digest grants no permission.
