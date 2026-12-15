// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;
public final class InstalledBuild {
 private InstalledBuild(){}
 public static String describe(String name,long code){
  String safe=(name!=null&&name.matches("[A-Za-z0-9._+-]{1,64}"))?name:"unknown";
  if(code<=0)return safe.equals("unknown")?"unavailable":safe+" (code unavailable)";
  return safe+" (code "+code+")";
 }
}
