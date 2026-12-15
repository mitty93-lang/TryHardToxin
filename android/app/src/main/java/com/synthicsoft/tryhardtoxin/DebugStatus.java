// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;
public final class DebugStatus {
 private DebugStatus() {}
 public static String report(String value) {
  if ("1".equals(value)) return "reported enabled; review in Developer options";
  if ("0".equals(value)) return "not confirmed off; verify in Developer options";
  return "unavailable; verify in Developer options";
 }
}
