// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;
public enum UpdateTriage {
 CONNECTING("Stays on contacting server",
  "Connect to a trusted Wi-Fi network, then retry from official Software update. Note the displayed message and local time. This screen alone does not identify what prevented the check."),
 DOWNLOAD("Download or install did not finish",
  "Check available storage, connect to Wi-Fi and charge the device. Retry using the official updater. If the same error returns, record the exact error for the manufacturer or carrier."),
 NO_UPDATE("No update offered",
  "Record the Android version, security patch date and Google Play system update date separately. Availability depends on the model, region and carrier. Confirm eligibility with the manufacturer or carrier.");
 private final String title, guidance;
 UpdateTriage(String title,String guidance){this.title=title;this.guidance=guidance;}
 public String title(){return title;}
 public String guidance(){return guidance;}
 public static String[] choices(){
  UpdateTriage[] all=values();
  String[] labels=new String[all.length];
  for(int i=0;i<all.length;i++)labels[i]=all[i].title();
  return labels;
 }
}
