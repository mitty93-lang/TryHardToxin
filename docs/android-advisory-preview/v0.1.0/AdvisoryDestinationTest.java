package com.synthicsoft.tryhardtoxin;
class AdvisoryDestinationTest {
 static void need(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  need(AdvisoryDestination.forManufacturer("Samsung")==AdvisoryDestination.SAMSUNG);
  need(AdvisoryDestination.forManufacturer(null)==AdvisoryDestination.ANDROID);
  need(AdvisoryDestination.forManufacturer("Samsung-like")==AdvisoryDestination.ANDROID);
  need(AdvisoryDestination.ANDROID.url().equals("https://source.android.com/docs/security/bulletin/asb-overview"));
  need(AdvisoryDestination.SAMSUNG.url().equals("https://security.samsungmobile.com/securityUpdate.smsb"));
  System.out.println("5 native advisory destination checks passed");
 }
}
