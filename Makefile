PYTHON ?= python3
export PYTHONDONTWRITEBYTECODE := 1
export CC CFLAGS

.PHONY: html check tags clean html2lex tex pdf pdf-release tarball installer \
        installer-ansi package release website changelog publish publish-html \
        publish-website publish-release publish-check
.NOTPARALLEL:

html:
	$(PYTHON) devel/tools/build_html.py build

check: html
	$(PYTHON) devel/tools/build_html.py check

tags:
	$(PYTHON) devel/tools/build_html.py tags

html2lex:
	$(PYTHON) devel/tools/build_tasks.py html2lex

tex: html2lex
	$(PYTHON) devel/tools/build_tasks.py tex

pdf: tex
	$(PYTHON) devel/tools/build_tasks.py pdf

pdf-release: pdf
	$(PYTHON) devel/tools/build_tasks.py pdf-release

tarball:
	$(PYTHON) devel/tools/build_tasks.py tarball

installer:
	$(PYTHON) devel/tools/build_tasks.py installer

installer-ansi:
	$(PYTHON) devel/tools/build_tasks.py installer-ansi

package: tarball installer

release: package pdf-release

website:
	$(PYTHON) devel/tools/build_tasks.py website

changelog:
	$(PYTHON) devel/tools/build_tasks.py changelog

publish-html: check
	$(PYTHON) devel/tools/build_tasks.py publish-html

publish-website: website
	$(PYTHON) devel/tools/build_tasks.py publish-website

publish-release: release
	$(PYTHON) devel/tools/build_tasks.py publish-release

publish-check:
	$(PYTHON) devel/tools/build_tasks.py publish-check

publish: publish-check
	$(MAKE) check website release
	$(PYTHON) devel/tools/build_tasks.py publish-html
	$(PYTHON) devel/tools/build_tasks.py publish-website
	$(PYTHON) devel/tools/build_tasks.py publish-release

clean:
	$(PYTHON) devel/tools/build_html.py clean
	$(PYTHON) devel/tools/build_tasks.py clean
