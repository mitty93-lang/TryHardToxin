package com.synthicsoft.tryhardtoxin;
public class DebugStatusTest {
 static void check(String in,String out) {
  if (!DebugStatus.report(in).equals(out)) throw new AssertionError(in);
 }
 public static void main(String[] args) {
  check("1","reported enabled; review in Developer options");
  check("0","not confirmed off; verify in Developer options");
  String unknown="unavailable; verify in Developer options";
  check(null,unknown); check("",unknown); check("not exposed",unknown); check("2",unknown);
  System.out.println("6 Java observation-label checks passed");
 }
}
