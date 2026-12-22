.PHONY: test doctor validate demo

test:
	bash tests/smoke.sh

doctor:
	python3 bin/factory doctor

validate:
	python3 bin/factory validate --plan

demo:
	FACTORY_STUB=1 python3 bin/factory run demo-mathx --no-merge
