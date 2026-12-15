package com.synthicsoft.tryhardtoxin;
class PrivateDnsObservationTest {
 static void check(String raw,String lead){
  if(!PrivateDnsObservation.report(raw).startsWith(lead))throw new AssertionError(raw);
 }
 public static void main(String[] args){
  check("off","reported off");
  check("opportunistic","automatic mode reported");
  check("hostname","provider mode reported");
  check(null,"mode unavailable"); check("not exposed","mode unavailable");
  check("example.invalid","mode unavailable");
  System.out.println("6 Java Private DNS observation checks passed");
 }
}
