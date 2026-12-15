// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;
import java.time.Duration;
import java.time.Instant;
import java.time.format.DateTimeParseException;
public final class AuditAge {
 private AuditAge(){}
 public static String saved(String text,Instant now){
  if(text==null)return "Saved report time unavailable";
  int end=text.indexOf('\n');
  if(end<1||end>64)return "Saved report time unavailable";
  final Instant when;
  try {when=Instant.parse(text.substring(0,end));}
  catch(DateTimeParseException e){return "Saved report time unavailable";}
  if(when.isAfter(now))return "Saved report time is later than device clock; age unknown";
  long minutes=Duration.between(when,now).toMinutes();
  if(minutes<1)return "Saved report age: less than one minute";
  if(minutes<60)return "Saved report age: "+minutes+" min";
  long hours=minutes/60;
  if(hours<48)return "Saved report age: "+hours+" h";
  return "Saved report age: "+(hours/24)+" d";
 }
}
