; ModuleID = "guruscript"
target triple = "x86_64-pc-windows-msvc"
target datalayout = ""

declare i32 @"printf"(i8* %".1", ...)

define i32 @"main"()
{
entry:
  %"check" = alloca i32
  store i32 10, i32* %"check"
  %".3" = alloca [24 x i8]
  store [24 x i8] c"Saaaarrr whattt saarrr\0a\00", [24 x i8]* %".3"
  %".5" = getelementptr [24 x i8], [24 x i8]* %".3", i32 0, i32 0
  %".6" = call i32 (i8*, ...) @"printf"(i8* %".5")
  ret i32 0
}
