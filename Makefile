SHELL := /bin/bash
.SHELLFLAGS := -eo pipefail -c

COURIER_SANS_DIR := CourierPrimeSans
COURIER_CODE_DIR := CourierPrimeCode
LIGATURIZER_DIR := Ligaturizer
BUILD_DIR := build
PATCHED_UFO_DIR := $(BUILD_DIR)/ufo
SOURCE_FONT_DIR := $(BUILD_DIR)/source
LIG_SOURCE_DIR := $(LIGATURIZER_DIR)/fonts/courier-prime-sans
LIG_OUTPUT_DIR := $(LIGATURIZER_DIR)/fonts/output
OUTPUT_DIR := fonts

COURIER_SANS_URL := https://github.com/quoteunquoteapps/CourierPrimeSans.git
COURIER_CODE_URL := https://github.com/quoteunquoteapps/CourierPrimeCode.git
LIGATURIZER_URL := https://github.com/ToxicFrog/Ligaturizer.git

STYLES := Regular Italic Bold BoldItalic
SOURCE_FONTS := $(addprefix $(SOURCE_FONT_DIR)/CourierPrimeSans-,$(addsuffix .otf,$(STYLES)))
LIG_FONTS := $(addprefix $(LIG_OUTPUT_DIR)/LigaCourierPrimeSans-,$(addsuffix .otf,$(STYLES)))
FINAL_FONTS := $(addprefix $(OUTPUT_DIR)/LigaCourierPrimeSans-,$(addsuffix .otf,$(STYLES)))

.DEFAULT_GOAL := all
.SECONDARY: $(SOURCE_FONTS) $(LIG_FONTS)

.PHONY: all build deps cleanup clean

all: build

build: deps $(FINAL_FONTS)

deps:
	@for tool in git python3 fontforge ttx; do \
		if ! command -v "$$tool" >/dev/null 2>&1; then \
			echo "$$tool is required." >&2; \
			exit 1; \
		fi; \
	done

$(COURIER_SANS_DIR)/.git:
	git clone --depth 1 $(COURIER_SANS_URL) $(COURIER_SANS_DIR)
	touch $(COURIER_SANS_DIR)/.make-cloned

$(COURIER_CODE_DIR)/.git:
	git clone --depth 1 $(COURIER_CODE_URL) $(COURIER_CODE_DIR)
	touch $(COURIER_CODE_DIR)/.make-cloned

$(LIGATURIZER_DIR)/.git:
	git clone --depth 1 $(LIGATURIZER_URL) $(LIGATURIZER_DIR)
	touch $(LIGATURIZER_DIR)/.make-cloned

$(LIGATURIZER_DIR)/fonts/fira/.git: $(LIGATURIZER_DIR)/.git
	git -C $(LIGATURIZER_DIR) submodule update --init --depth 1 fonts/fira

$(PATCHED_UFO_DIR)/.patched: $(COURIER_SANS_DIR)/.git $(COURIER_CODE_DIR)/.git scripts/patch_courier_prime_sans_ufo.py
	rm -rf $(PATCHED_UFO_DIR)
	mkdir -p $(PATCHED_UFO_DIR)
	cp -R $(COURIER_SANS_DIR)/ufo/. $(PATCHED_UFO_DIR)/
	python3 scripts/patch_courier_prime_sans_ufo.py \
		--sans-ufo-dir $(PATCHED_UFO_DIR) \
		--code-ufo-dir $(COURIER_CODE_DIR)/ufo
	touch $@

$(SOURCE_FONT_DIR)/CourierPrimeSans-%.otf: $(PATCHED_UFO_DIR)/.patched scripts/compile_ufo.py
	@case "$*" in \
		Regular) ufo="Courier Prime Sans.ufo" ;; \
		Italic) ufo="Courier Prime Sans Italic.ufo" ;; \
		Bold) ufo="Courier Prime Sans Bold.ufo" ;; \
		BoldItalic) ufo="Courier Prime Sans Bold Italic.ufo" ;; \
		*) echo "unknown style: $*" >&2; exit 1 ;; \
	esac; \
	fontforge -lang=py -script scripts/compile_ufo.py \
		"$(PATCHED_UFO_DIR)/$$ufo" "$*" "$@"

$(LIG_SOURCE_DIR)/.prepared: $(SOURCE_FONTS) $(LIGATURIZER_DIR)/.git
	rm -rf $(LIG_SOURCE_DIR)
	mkdir -p $(LIG_SOURCE_DIR)
	cp $(SOURCE_FONTS) $(LIG_SOURCE_DIR)/
	@for font in $(notdir $(SOURCE_FONTS)); do test -f "$(LIG_SOURCE_DIR)/$$font"; done
	touch $@

$(LIGATURIZER_DIR)/.built-courier-prime-sans: $(LIG_SOURCE_DIR)/.prepared $(LIGATURIZER_DIR)/fonts/fira/.git scripts/ligaturize_courier_prime_sans.py
	cd $(LIGATURIZER_DIR) && fontforge -lang=py -script \
		../scripts/ligaturize_courier_prime_sans.py 2>&1 \
		| grep -Fv 'This contextual rule applies no lookups.' \
		| grep -Fv 'Bad device table'
	@for font in $(LIG_FONTS); do test -f "$$font"; done
	touch $@

$(LIG_OUTPUT_DIR)/LigaCourierPrimeSans-%.otf: $(LIGATURIZER_DIR)/.built-courier-prime-sans
	@test -f "$@"

$(OUTPUT_DIR):
	mkdir -p $@

$(OUTPUT_DIR)/LigaCourierPrimeSans-%.otf: $(LIG_OUTPUT_DIR)/LigaCourierPrimeSans-%.otf scripts/set_fixed_pitch.py | $(OUTPUT_DIR)
	cp "$<" "$@"
	python3 scripts/set_fixed_pitch.py "$@"

cleanup:
	rm -rf $(BUILD_DIR) $(LIG_SOURCE_DIR)
	rm -f $(LIGATURIZER_DIR)/.built-courier-prime-sans $(LIG_FONTS)
	@for dir in $(COURIER_SANS_DIR) $(COURIER_CODE_DIR) $(LIGATURIZER_DIR); do \
		if test -f "$$dir/.make-cloned"; then rm -rf "$$dir"; fi; \
	done

clean: cleanup
	rm -rf $(OUTPUT_DIR)
