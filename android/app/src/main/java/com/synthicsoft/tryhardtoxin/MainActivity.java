package com.synthicsoft.tryhardtoxin;
import android.app.*;
import android.app.admin.*;
import android.content.*;
import android.graphics.Color;
import android.net.*;
import android.os.*;
import android.provider.Settings;
import android.view.*;
import android.widget.*;
import java.time.LocalDate;

public final class MainActivity extends Activity {
 private LinearLayout content; private TextView summary;
 private final SavedAuditDisclosure disclosure=new SavedAuditDisclosure();
 private Button disclosureButton;
 private AlertDialog activeShareReview;
 private final int ink=0xff172b32, teal=0xff006c65;
 private DevicePolicyManager dpm; private ComponentName admin;
 private static final String REFERENCE="2026-12-05";
 @Override public void onCreate(Bundle b){super.onCreate(b);
  getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
  dpm=getSystemService(DevicePolicyManager.class);admin=new ComponentName(this,Admin.class);ScrollView scroll=new ScrollView(this);scroll.setFillViewport(true);scroll.setFitsSystemWindows(true);content=new LinearLayout(this);content.setOrientation(1);content.setPadding(dp(22),dp(20),dp(22),dp(30));content.setBackgroundColor(0xfff0f6f5);scroll.addView(content);setContentView(scroll);heading("SYNTHICSOFT LABS  /  MOBILE SECURITY",14);markAccessibleHeading(heading("TryHardToxin",34));heading("Update. Harden. Verify.",19);summary=heading("",16);
 section("00 / Autonomous protection");button("Run protection cycle now",()->{Guardian.cycle(this);refresh();});button("Pause periodic protection",()->{notice(Guardian.pause(this));refresh();});button("Resume periodic protection",()->{Guardian.resume(this);Guardian.cycle(this);refresh();});section("01 / Update every supported layer");button("System & firmware updates",this::openUpdateScreen);button("Troubleshoot an update check",this::showUpdateTriage);button("Google Play system update / security",()->open(Settings.ACTION_SECURITY_SETTINGS));button("Google Play app updates",()->market("com.android.vending","market://search?q=updates"));button("Galaxy Store / Samsung apps",()->market("com.sec.android.app.samsungapps","samsungapps://MainPage"));button("OEM security advisories",()->openAdvisory(AdvisoryDestination.forManufacturer(Build.MANUFACTURER)));
 section("02 / Reduce attack surface");button("Review screen lock & Play Protect",()->open(Settings.ACTION_SECURITY_SETTINGS));button("Review unknown app installation",()->open(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES));button("Review accessibility services",()->open(Settings.ACTION_ACCESSIBILITY_SETTINGS));button("Review notification access",()->open("android.settings.ACTION_NOTIFICATION_LISTENER_SETTINGS"));button("Review overlay permissions",()->open(Settings.ACTION_MANAGE_OVERLAY_PERMISSION));button("Review VPN",()->open(Settings.ACTION_VPN_SETTINGS));button("Review DNS, proxy & network",()->open(Settings.ACTION_WIRELESS_SETTINGS));button("Review developer / USB / wireless debugging",()->open(Settings.ACTION_APPLICATION_DEVELOPMENT_SETTINGS));button("Review installed applications",()->open(Settings.ACTION_APPLICATION_SETTINGS));
 section("03 / Managed device automation");button("Enable automatic OTA policy (device owner)",()->policy(true));button("Restore previous OTA policy",()->policy(false));
 section("04 / Verify & export");button("Refresh local audit",this::refresh);disclosureButton=button(disclosure.label(),()->{disclosure.toggle();refresh();});button("Review & share limited audit",this::showLimitedAuditDialog);button("Delete saved audit report",this::showDeleteSavedAuditDialog);button("Android security bulletins",()->openAdvisory(AdvisoryDestination.ANDROID));heading("Local-only audit. No root, telemetry or account. External advisory pages open in your browser. OEM availability controls actual updates. A reported patch or setting is not proof of absence of compromise.",14);Guardian.schedule(this);Guardian.cycle(this);refresh();}
 private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
 private TextView heading(String s,int size){TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(ink);t.setPadding(0,dp(7),0,dp(7));content.addView(t);return t;}
 private void markAccessibleHeading(TextView t){
  if(Build.VERSION.SDK_INT>=28){t.setAccessibilityHeading(true);}
 }
 private void section(String s){TextView t=heading(s,18);t.setTextColor(teal);t.setTypeface(null,1);markAccessibleHeading(t);}
 private Button button(String s,Runnable r){Button b=new Button(this);b.setAllCaps(false);b.setText(s);b.setTextColor(ink);b.setMinHeight(dp(52));b.setOnClickListener(v->r.run());content.addView(b,new LinearLayout.LayoutParams(-1,-2));return b;}
 private void showUpdateTriage(){
  new AlertDialog.Builder(this).setTitle("What did the updater show?")
   .setItems(UpdateTriage.choices(),(dialog,choice)->notice(UpdateTriage.values()[choice].guidance()))
   .setNegativeButton("Cancel",null).show();
 }
 private void openUpdateScreen(){
  UpdateScreenRoute.Outcome result=UpdateScreenRoute.launch(route->{
   final String action;
   switch(route){
    case UPDATES: action="android.settings.SYSTEM_UPDATE_SETTINGS"; break;
    case DEVICE_INFO: action=Settings.ACTION_DEVICE_INFO_SETTINGS; break;
    default: action=Settings.ACTION_SETTINGS;
   }
   try {startActivity(new Intent(action));return UpdateScreenRoute.Attempt.OPENED;}
   catch(ActivityNotFoundException missing){return UpdateScreenRoute.Attempt.MISSING;}
   catch(SecurityException denied){return UpdateScreenRoute.Attempt.DENIED;}
  });
  if(result==UpdateScreenRoute.Outcome.DENIED)
   notice("Android denied this Settings request. No alternate route was attempted.");
  else if(result==UpdateScreenRoute.Outcome.UNAVAILABLE)
   notice("No update Settings screen opened. Open Settings and search for Software update.");
  else if(result!=UpdateScreenRoute.Outcome.UPDATES)
   Toast.makeText(this,"Search Settings for Software update.",Toast.LENGTH_LONG).show();
 }
 private void open(String action){try{startActivity(new Intent(action));}catch(ActivityNotFoundException e){notice(SettingsAccessOutcome.of(false,false).notice());}catch(SecurityException e){notice(SettingsAccessOutcome.of(false,true).notice());}}
 private void market(String pkg,String uri){try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(uri)).setPackage(pkg));notice("Open the store's Manage apps / Updates section and select Update all.");}catch(ActivityNotFoundException e){notice(SettingsAccessOutcome.of(true,false).notice());}catch(SecurityException e){notice(SettingsAccessOutcome.of(true,true).notice());}}
 private void openAdvisory(AdvisoryDestination destination){
  new AlertDialog.Builder(this).setTitle(destination.label()).setMessage(destination.url())
   .setNegativeButton("Cancel",null).setPositiveButton("Open",(dialog,which)->{
    try {startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(destination.url())));}
    catch(ActivityNotFoundException|SecurityException e){notice("No permitted browser opened this advisory.");}
   }).show();
 }
 AlertDialog showDeleteSavedAuditDialog(){
  return new AlertDialog.Builder(this).setTitle("Delete saved audit report?")
   .setMessage("This removes the current local report. Security settings stay unchanged. A later protection cycle can save a new report.")
   .setNegativeButton("Cancel",null).setPositiveButton("Delete",(dialog,which)->{
    boolean deleted=Guardian.deleteSavedAudit(this);
    disclosure.collapse();
    refresh();
    notice(deleted?"Saved audit report deleted.":"Deletion could not be confirmed.");
   }).show();
 }
 AlertDialog showLimitedAuditDialog(){
  expireShareReview();
  KeyguardManager k=getSystemService(KeyguardManager.class);
  LockObservation lock=LockObservation.read(k==null?null:k::isDeviceSecure);
  String shared=SafeAuditShare.summary(Build.VERSION.SDK_INT,lock!=LockObservation.UNKNOWN,lock==LockObservation.CONFIGURED);
  AlertDialog preview=new AlertDialog.Builder(this).setTitle("Review what will be shared").setMessage(shared)
   .setNegativeButton("Cancel",null).setPositiveButton("Share",(dialog,which)->{
    if(dialog!=activeShareReview)return;
    activeShareReview=null;
    Intent i=new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT,shared);
    try {startActivity(Intent.createChooser(i,"Share limited Android audit"));}
    catch(ActivityNotFoundException|SecurityException unavailable){
     notice("Android did not open the share sheet. The audit was not shared.");
    }
   }).create();
  activeShareReview=preview;
  preview.setOnDismissListener(d->{if(activeShareReview==d)activeShareReview=null;});
  preview.show();
  return preview;
 }
 private void expireShareReview(){
  AlertDialog stale=activeShareReview;
  activeShareReview=null;
  if(stale!=null)stale.dismiss();
 }
 private void notice(String s){new AlertDialog.Builder(this).setMessage(s).setPositiveButton("OK",null).show();}
 private boolean owner(){return dpm!=null&&dpm.isDeviceOwnerApp(getPackageName());}
 private String patch(){return PatchDateReview.describe(Build.VERSION.SECURITY_PATCH,LocalDate.parse(REFERENCE),LocalDate.now());}
 private String global(String key){try{String v=Settings.Global.getString(getContentResolver(),key);return v==null?"not exposed":v;}catch(SecurityException e){return "not exposed";}}
 @SuppressWarnings("deprecation")
 private String installedBuild(){
  try {
   android.content.pm.PackageInfo info=getPackageManager().getPackageInfo(getPackageName(),0);
   long code=Build.VERSION.SDK_INT>=28?info.getLongVersionCode():info.versionCode;
   return InstalledBuild.describe(info.versionName,code);
  } catch(android.content.pm.PackageManager.NameNotFoundException|SecurityException e) {
   return "unavailable";
  }
 }
 private String appInternetPermission(){
  try {
   int result=checkSelfPermission(android.Manifest.permission.INTERNET);
   if(result==android.content.pm.PackageManager.PERMISSION_GRANTED)return "granted";
   if(result==android.content.pm.PackageManager.PERMISSION_DENIED)return "not granted";
  } catch(SecurityException unavailable){return "unavailable";}
  return "unavailable";
 }
 private void refresh(){if(summary==null)return;if(disclosureButton!=null)disclosureButton.setText(disclosure.label());KeyguardManager k=getSystemService(KeyguardManager.class);String saved=Guardian.latest(this);java.time.Instant observed=java.time.Instant.now();summary.setText("Installed TryHardToxin: "+installedBuild()+"\n"+Build.MANUFACTURER+" "+Build.MODEL+"\nAndroid "+Build.VERSION.RELEASE+" / API "+Build.VERSION.SDK_INT+"\nSecurity patch: "+Build.VERSION.SECURITY_PATCH+"\n"+patch()+"\nScreen lock: "+LockObservation.read(k==null?null:k::isDeviceSecure).label()+"\nUSB debugging: "+DebugStatus.report(global("adb_enabled"))+"\nWireless debugging: "+DebugStatus.report(global("adb_wifi_enabled"))+"\nPrivate DNS: "+PrivateDnsObservation.report(global("private_dns_mode"))+"\nThis app's Internet permission: "+appInternetPermission()+"\nManaged owner: "+owner()+"\nBoot integrity, modem, vendor firmware: verify with OEM or USB companion.\nAudit display refreshed: "+observed+"\n\nSaved Guardian report:\n"+AuditAge.saved(saved,observed)+"\n"+Guardian.reportSaveLabel()+"\nPeriodic protection: "+Guardian.registrationLabel(this)+"\n"+disclosure.body(saved));}
 private void policy(boolean enable){if(!owner()){notice("Available only on an already provisioned, authorized device-owner deployment. Personal devices use the update settings above.");return;}new AlertDialog.Builder(this).setTitle(enable?"Enable automatic OTA?":"Restore update policy?").setMessage("Updates may reboot your device. Back up your data first. No owner provisioning is performed by this app.").setNegativeButton("Cancel",null).setPositiveButton("Apply",(d,w)->{try{android.content.SharedPreferences prefs=getSharedPreferences("policy",0);if(enable){if(prefs.contains("saved")){notice("Already journaled. Restore before changing again.");return;}SystemUpdatePolicy previous=dpm.getSystemUpdatePolicy();if(previous!=null){notice("Existing update policy detected. Preserve it and use your administrator workflow.");return;}if(!prefs.edit().putBoolean("saved",true).commit()){notice("Could not persist rollback journal.");return;}dpm.setSystemUpdatePolicy(admin,SystemUpdatePolicy.createAutomaticInstallPolicy());notice("Automatic policy configured; actual update availability is controlled by the OEM.");}else{if(!prefs.contains("saved")){notice("No local rollback journal.");return;}SystemUpdatePolicy current=dpm.getSystemUpdatePolicy();if(current!=null&&current.getPolicyType()!=SystemUpdatePolicy.TYPE_INSTALL_AUTOMATIC){notice("Policy changed externally; refusing to overwrite it.");return;}dpm.setSystemUpdatePolicy(admin,null);prefs.edit().remove("saved").apply();notice("Prior unset policy restored.");}refresh();}catch(RuntimeException e){notice("Policy not completed: "+e.getClass().getSimpleName());}}).show();}
 @Override public void onWindowFocusChanged(boolean focused){
  super.onWindowFocusChanged(focused);
  if(!focused&&disclosure.isExpanded()){
   disclosure.collapse();
   refresh();
  }
 }
 @Override protected void onResume(){super.onResume();refresh();}
 @Override protected void onPause(){expireShareReview();disclosure.collapse();refresh();super.onPause();}
}
