# Scratch scalar-mini BIOS package for the CPU 1000-case RTL replay.
# Reuses the locked upstream BIOS sources and adds only the scalar session
# and operator kernel; the missing historical smoke hooks are not referenced
# in standalone student-mini mode.
include ../include/generated/variables.mak
override BIOS_DIRECTORY := $(SOC_DIRECTORY)/software/bios
UPSTREAM_BIOS_DIRECTORY := $(BIOS_DIRECTORY)
include $(UPSTREAM_BIOS_DIRECTORY)/Makefile
COURSE_MINI_ENTRY_OBJECTS ?= student_mini_session.o
OBJECTS += $(COURSE_MINI_ENTRY_OBJECTS) student_mini_scalar.o operator_scalar.o
bios.elf: $(COURSE_MINI_ENTRY_OBJECTS) student_mini_scalar.o operator_scalar.o
CFLAGS += -ffp-contract=off -fno-fast-math -I$(UPSTREAM_BIOS_DIRECTORY) -I$(COURSE_ROOT)/software/include
VPATH = $(COURSE_ROOT)/integration/litex/bios:$(COURSE_ROOT)/software:$(UPSTREAM_BIOS_DIRECTORY):$(UPSTREAM_BIOS_DIRECTORY)/cmds:$(CPU_DIRECTORY)
