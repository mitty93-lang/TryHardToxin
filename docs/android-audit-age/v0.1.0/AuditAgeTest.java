package com.synthicsoft.tryhardtoxin;
import java.time.Instant;
class AuditAgeTest {
 static final Instant NOW=Instant.parse("2026-12-15T10:12:00Z");
 static void check(String row,String want){if(!AuditAge.saved(row,NOW).equals(want))throw new AssertionError(row);}
 public static void main(String[] args){
  check("2026-12-15T10:11:30Z\nresult","Saved report age: less than one minute");
  check("2026-12-15T10:00:00Z\nresult","Saved report age: 12 min");
  check("2026-12-15T07:12:00Z\nresult","Saved report age: 3 h");
  check("2026-12-11T10:12:00Z\nresult","Saved report age: 4 d");
  check("2026-12-15T10:13:00Z\nresult","Saved report time is later than device clock; age unknown");
  check("No cycle recorded yet","Saved report time unavailable");
  check("wrong\nresult","Saved report time unavailable");
  check(null,"Saved report time unavailable");
  System.out.println("8 native audit age checks passed");
 }
}
