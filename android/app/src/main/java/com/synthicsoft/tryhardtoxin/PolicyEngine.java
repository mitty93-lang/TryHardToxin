package com.synthicsoft.tryhardtoxin;
import java.util.ArrayList;
import java.util.List;

/** Pure policy transaction; Android adapter and synthetic tests share this engine. */
public final class PolicyEngine {
 public static final String[] RULES={"no_install_unknown_sources_globally","ensure_verify_apps","no_debugging_features","no_add_user","no_config_credentials"};
 public interface Adapter {
  boolean owner(); boolean enabled(); boolean supports(String rule);
  boolean ownRestriction(String rule); boolean effectiveRestriction(String rule);
  void addRestriction(String rule); boolean journal(String key);
  int otaType(); void automaticOta(); boolean hasFreezePeriods();
 }
 public static List<String> run(Adapter a){
  List<String> out=new ArrayList<>();
  if(!a.enabled()){out.add("PAUSED");return out;}
  if(!a.owner()){out.add("PERSONAL_DEVICE: audit only");return out;}
  try{
   if(a.otaType()==0){
    if(!a.journal("ota"))out.add("OTA: journal failure");
    else if(!a.owner()||!a.enabled()){out.add("STOP: authorization changed");return out;}
    else if(a.otaType()!=0)out.add("OTA: existing policy preserved");
    else {a.automaticOta();out.add(a.otaType()==1?"OTA: automatic verified":"OTA: unverified");}
   }
   else out.add(a.otaType()==1&&!a.hasFreezePeriods()?"OTA: automatic configured":"OTA: existing policy preserved");
  }catch(RuntimeException e){out.add("OTA: failed "+e.getClass().getSimpleName());}
  for(String rule:RULES){
   if(!a.owner()||!a.enabled()){out.add("STOP: authorization changed");break;}
   try{
    if(!a.supports(rule)){out.add(rule+": unsupported");continue;}
    if(a.effectiveRestriction(rule)){out.add(rule+": effective already");continue;}
    if(!a.journal(rule)){out.add(rule+": journal failure");continue;}
    if(!a.owner()||!a.enabled()){out.add("STOP: authorization changed");break;}
    if(a.effectiveRestriction(rule)){out.add(rule+": effective already");continue;}
    a.addRestriction(rule);
    out.add(rule+(a.ownRestriction(rule)&&a.effectiveRestriction(rule)?": verified":": unverified"));
   }catch(RuntimeException e){out.add(rule+": failed "+e.getClass().getSimpleName());}
  }
  return out;
 }
}
