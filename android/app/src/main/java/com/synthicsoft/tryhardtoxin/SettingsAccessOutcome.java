// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;
public enum SettingsAccessOutcome {
 SETTINGS_MISSING("This Settings screen is not available. Search for the setting in Android Settings."),
 SETTINGS_DENIED("Android did not permit TryHardToxin to open this Settings screen. No alternate route was attempted."),
 STORE_MISSING("This store screen is not available. Use the original trusted store to review updates."),
 STORE_DENIED("Android did not permit TryHardToxin to open the store. No alternate route was attempted.");
 private final String notice;
 SettingsAccessOutcome(String notice){this.notice=notice;}
 public String notice(){return notice;}
 public static SettingsAccessOutcome of(boolean store,boolean denied){
  if(store)return denied?STORE_DENIED:STORE_MISSING;
  return denied?SETTINGS_DENIED:SETTINGS_MISSING;
 }
}
