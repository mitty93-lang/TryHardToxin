// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;
public enum AdvisoryDestination {
 ANDROID("Android Security Bulletins","https://source.android.com/docs/security/bulletin/asb-overview"),
 SAMSUNG("Samsung Mobile Security","https://security.samsungmobile.com/securityUpdate.smsb");
 private final String label, url;
 AdvisoryDestination(String label,String url){this.label=label;this.url=url;}
 public String label(){return label;}
 public String url(){return url;}
 public static AdvisoryDestination forManufacturer(String name){
  return "samsung".equalsIgnoreCase(name)?SAMSUNG:ANDROID;
 }
}
