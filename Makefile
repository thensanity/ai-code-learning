CXX ?= clang++
CXXFLAGS ?= -std=c++17 -O2 -Wall -Wextra -pedantic -MMD -MP
TARGET := ai_playground
SRC := $(wildcard src/*.cpp)
OBJ := $(SRC:.cpp=.o)
DEP := $(OBJ:.o=.d)
PYTHON ?= python3
LESSON ?= list

.PHONY: all clean run list python-lesson python-lab-all python-compile

all: $(TARGET)

$(TARGET): $(OBJ)
	$(CXX) $(CXXFLAGS) -o $@ $(OBJ)

src/%.o: src/%.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

run: $(TARGET)
	./$(TARGET) all

list: $(TARGET)
	./$(TARGET) list

python-lesson:
	$(PYTHON) python/ai_learning_lab.py $(LESSON)

python-lab-all:
	$(PYTHON) python/ai_learning_lab.py all

python-compile:
	$(PYTHON) -m py_compile python/ai_learning_lab.py python/ai_playground.py

clean:
	rm -f $(OBJ) $(DEP) $(TARGET)

-include $(DEP)
