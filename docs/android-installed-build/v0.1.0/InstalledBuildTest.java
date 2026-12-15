package com.synthicsoft.tryhardtoxin;
class InstalledBuildTest {
 static void check(String n,long c,String expected){if(!InstalledBuild.describe(n,c).equals(expected))throw new AssertionError();}
 public static void main(String[] args){
  check("0.5.1",7,"0.5.1 (code 7)");
  check("0.5.1-debug",4294967303L,"0.5.1-debug (code 4294967303)");
  check(null,7,"unknown (code 7)");
  check("bad\nrow",7,"unknown (code 7)");
  check("0.5.1",0,"0.5.1 (code unavailable)");
  check(null,0,"unavailable");
  System.out.println("6 installed build observation checks passed");
 }
}
