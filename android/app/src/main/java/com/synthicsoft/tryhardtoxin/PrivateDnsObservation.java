// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;
public final class PrivateDnsObservation {
 private PrivateDnsObservation(){}
 public static String report(String raw){
  if("off".equals(raw))return "reported off; confirm in Android Settings";
  if("opportunistic".equals(raw))return "automatic mode reported; encrypted DNS not verified";
  if("hostname".equals(raw))return "provider mode reported; reachability and encryption not verified";
  return "mode unavailable; verify in Android Settings";
 }
}
