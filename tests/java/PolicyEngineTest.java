package com.synthicsoft.tryhardtoxin;
import java.util.*;
public class PolicyEngineTest {
 static class Fake implements PolicyEngine.Adapter {
  boolean owner=true,enabled=true,journal=true,freeze=false;int ota=0,writes=0;String denied="",ignored="",unsupported="";Set<String> own=new HashSet<>(),effective=new HashSet<>();
  public boolean owner(){return owner;}public boolean enabled(){return enabled;}public boolean supports(String r){return !unsupported.equals(r);}
  public boolean ownRestriction(String r){return own.contains(r);}public boolean effectiveRestriction(String r){return effective.contains(r);}
  public void addRestriction(String r){writes++;if(r.equals(denied))throw new SecurityException();if(!r.equals(ignored)){own.add(r);effective.add(r);}}
  public boolean journal(String r){return journal;}public int otaType(){return ota;}public void automaticOta(){writes++;ota=1;}public boolean hasFreezePeriods(){return freeze;}
 }
 static int n=0;static void check(boolean b){if(!b)throw new AssertionError("test "+(n+1));n++;}
 public static void main(String[] args){
  Fake f=new Fake();check(PolicyEngine.run(f).size()==6&&f.writes==6&&f.ota==1&&f.own.size()==5);PolicyEngine.run(f);check(f.writes==6);
  f=new Fake();f.owner=false;check(PolicyEngine.run(f).get(0).startsWith("PERSONAL")&&f.writes==0);
  f=new Fake();f.enabled=false;check(PolicyEngine.run(f).contains("PAUSED")&&f.writes==0);
  f=new Fake();f.journal=false;check(PolicyEngine.run(f).stream().allMatch(x->x.contains("journal failure"))&&f.writes==0);
  f=new Fake();f.ota=2;check(PolicyEngine.run(f).get(0).contains("preserved")&&f.ota==2);
  f=new Fake();f.ota=1;f.freeze=true;check(PolicyEngine.run(f).get(0).contains("preserved")&&f.ota==1);
  f=new Fake();f.denied=PolicyEngine.RULES[0];check(PolicyEngine.run(f).get(1).contains("failed")&&f.own.size()==4);
  f=new Fake();f.ignored=PolicyEngine.RULES[1];check(PolicyEngine.run(f).get(2).contains("unverified")&&f.own.size()==4);
  f=new Fake();f.unsupported=PolicyEngine.RULES[0];check(PolicyEngine.run(f).get(1).contains("unsupported")&&f.writes==5);
  f=new Fake();f.effective.add(PolicyEngine.RULES[0]);check(PolicyEngine.run(f).get(1).contains("already")&&f.writes==5&&!f.own.contains(PolicyEngine.RULES[0]));
  f=new Fake();PolicyEngine.run(f);check(f.effective.contains("no_add_user")&&f.effective.contains("no_config_credentials"));
  f.effective.remove("no_config_credentials");f.own.remove("no_config_credentials");PolicyEngine.run(f);check(f.effective.contains("no_config_credentials"));
  f=new Fake(){public boolean journal(String key){owner=false;return true;}};
  check(PolicyEngine.run(f).equals(List.of("STOP: authorization changed"))&&f.writes==0);
  f=new Fake(){public boolean journal(String key){if(!key.equals("ota"))enabled=false;return true;}};
  check(PolicyEngine.run(f).contains("STOP: authorization changed")&&f.writes==1&&f.own.isEmpty());
  f=new Fake(){public boolean journal(String key){if(key.equals("ota"))ota=2;return true;}};
  check(PolicyEngine.run(f).get(0).contains("preserved")&&f.writes==5&&f.ota==2);
  f=new Fake(){public boolean journal(String key){if(!key.equals("ota"))effective.add(key);return true;}};
  check(PolicyEngine.run(f).stream().skip(1).allMatch(x->x.endsWith("effective already"))&&f.writes==1&&f.own.isEmpty());
  System.out.println("PolicyEngine: "+n+"/"+n+" synthetic tests passed");
 }
}
