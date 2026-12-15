// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;

import android.app.AlertDialog;
import android.app.Instrumentation;
import android.app.KeyguardManager;
import android.content.DialogInterface;
import android.content.Intent;
import android.content.IntentFilter;
import android.os.Build;
import android.widget.TextView;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

@RunWith(AndroidJUnit4.class)
public class AuditShareBoundaryTest {
 @Test public void reviewShowsOnlyTwoAuditFieldsAndCancelDoesNotShare(){
  Instrumentation inst=InstrumentationRegistry.getInstrumentation();
  Instrumentation.ActivityMonitor chooser=inst.addMonitor(
      new IntentFilter(Intent.ACTION_CHOOSER),null,true);
  try(ActivityScenario<MainActivity> scene=ActivityScenario.launch(MainActivity.class)){
   scene.onActivity(a->{
    KeyguardManager keyguard=a.getSystemService(KeyguardManager.class);
    String lock=keyguard==null?"unknown":keyguard.isDeviceSecure()?"configured":"review";
    AlertDialog dialog=a.showLimitedAuditDialog();
    assertTrue(dialog.isShowing());
    TextView message=dialog.findViewById(android.R.id.message);
    assertNotNull(message);
    assertEquals("TryHardToxin: limited Android audit\nAPI level: "+Build.VERSION.SDK_INT
      +"\nScreen lock: "+lock+"\nThis summary reflects reported settings, not device integrity.",
      message.getText().toString());
    assertEquals("Share",dialog.getButton(DialogInterface.BUTTON_POSITIVE).getText().toString());
    assertEquals("Cancel",dialog.getButton(DialogInterface.BUTTON_NEGATIVE).getText().toString());
    assertTrue(dialog.getButton(DialogInterface.BUTTON_NEGATIVE).performClick());
   });
   inst.waitForIdleSync();
   assertEquals(0,chooser.getHits());
  } finally {
   inst.removeMonitor(chooser);
  }
 }
}
