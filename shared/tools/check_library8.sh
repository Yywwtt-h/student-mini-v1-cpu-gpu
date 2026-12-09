#!/bin/bash
W=/home/ywt/gpu-resignoff/sources/build/student-mini/gpu-platform-rtl/990eeeef2be2652e457bfd84e039f51daadec28ef7b3871653ae3f39c419afe3
grep -n 'ld.bfd\|error\|undefined reference' "$W/library.log" | tail -6
