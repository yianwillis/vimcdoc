# Forward historical make invocations to the repository build.
.DEFAULT_GOAL := html
TARGETS := html check tags clean html2lex tex pdf pdf-release tarball installer installer-ansi package release website changelog publish publish-html publish-website publish-release publish-check
.PHONY: $(TARGETS)
$(TARGETS):
	$(MAKE) -C .. $@
