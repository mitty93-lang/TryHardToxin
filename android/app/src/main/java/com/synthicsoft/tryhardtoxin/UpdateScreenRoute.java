// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;
public final class UpdateScreenRoute {
 private UpdateScreenRoute(){}
 public enum Screen { UPDATES, DEVICE_INFO, SETTINGS }
 public enum Attempt { OPENED, MISSING, DENIED }
 public enum Outcome { UPDATES, DEVICE_INFO, SETTINGS, UNAVAILABLE, DENIED }
 @FunctionalInterface public interface Launcher {Attempt open(Screen screen);}
 public static Outcome launch(Launcher launcher){
  for(Screen s:Screen.values()){
   Attempt a=launcher.open(s);
   if(a==Attempt.OPENED)return Outcome.valueOf(s.name());
   if(a==Attempt.DENIED)return Outcome.DENIED;
  }
  return Outcome.UNAVAILABLE;
 }
}
