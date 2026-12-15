package com.synthicsoft.tryhardtoxin;

public class SafeAuditShareTest {
 static void must(boolean test){if(!test)throw new AssertionError();}
 public static void main(String[] args){
  String expected="TryHardToxin: limited Android audit\nAPI level: 35\nScreen lock: configured\nThis summary reflects reported settings, not device integrity.";
  must(SafeAuditShare.summary(35,true,true).equals(expected));
  must(SafeAuditShare.summary(35,true,false).contains("Screen lock: review"));
  must(SafeAuditShare.summary(35,false,true).contains("Screen lock: unknown"));
  must(SafeAuditShare.summary(-1,false,false).contains("API level: unknown"));
  must(SafeAuditShare.summary(1001,true,true).contains("API level: unknown"));
  System.out.println("5 exact Java export-minimization checks passed");
 }
}
