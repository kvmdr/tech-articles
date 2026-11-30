# tech-articles

Technical articles published to Zenn and Qiita.

* `articles/` Zenn articles (deployed by the Zenn GitHub integration)
* `public/` Qiita articles (published by the workflow in `.github/workflows/publish.yml`, needs the `QIITA_TOKEN` secret)
* `devto/` English articles, published to dev.to and to blog.kvmdr.ai (Hashnode, pointing back to dev.to) by `.github/workflows/devto.yml`; needs the `DEVTO_API_KEY` and `HASHNODE_TOKEN` secrets; ids kept in `devto/ids.json` and `hashnode/ids.json`
* `images/` images used by all of them
