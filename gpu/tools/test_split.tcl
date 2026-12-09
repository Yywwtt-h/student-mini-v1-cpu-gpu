puts "SPLIT_EXISTS [info exists env(STUDENT_MINI_SPLIT)]"
if {[info exists env(STUDENT_MINI_SPLIT)]} {
  puts "SPLIT_RAW <$env(STUDENT_MINI_SPLIT)> LEN [llength $env(STUDENT_MINI_SPLIT)]"
}
puts "DONE"
