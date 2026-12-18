# Asur Unity - build the mod pack from the files in src/
#
#   make            build build/asur_unity.pack
#   make install    build, then copy the pack and its thumbnail into the game's data folder
#   make clean      delete build/
#
# Override the Python command or the game folder if yours differ, e.g.
#   make PYTHON=python3
#   make install DATA_DIR="D:/SteamLibrary/steamapps/common/Total War WARHAMMER III/data"

PYTHON   ?= python
DATA_DIR ?= C:/Program Files (x86)/Steam/steamapps/common/Total War WARHAMMER III/data

SOURCES := $(wildcard src/db/*.tsv) $(wildcard src/text/*.tsv) $(wildcard src/script/*.lua) \
           tools/build.py tools/pack_writer.py tools/tables.py

.PHONY: pack install clean

pack: build/asur_unity.pack

build/asur_unity.pack: $(SOURCES)
	$(PYTHON) tools/build.py

install: pack
	cp build/asur_unity.pack "$(DATA_DIR)/asur_unity.pack"
	cp workshop/asur_unity.png "$(DATA_DIR)/asur_unity.png"

clean:
	rm -rf build
