// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;

import android.app.AlertDialog;
import android.app.Instrumentation;
import android.content.DialogInterface;
import android.content.Intent;
import android.content.IntentFilter;
import android.widget.Button;
import androidx.lifecycle.Lifecycle;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import java.util.concurrent.atomic.AtomicReference;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

@RunWith(AndroidJUnit4.class)
public class AuditShareExpiryTest {
 @Test public void pauseExpiresPreviewAndStaleButtonCannotShare(){
  Instrumentation inst=InstrumentationRegistry.getInstrumentation();
  Instrumentation.ActivityMonitor chooser=inst.addMonitor(
      new IntentFilter(Intent.ACTION_CHOOSER),null,true);
  AtomicReference<AlertDialog> old=new AtomicReference<>();
  AtomicReference<Button> staleShare=new AtomicReference<>();
  try(ActivityScenario<MainActivity> scene=ActivityScenario.launch(MainActivity.class)){
   scene.onActivity(a->{
    AlertDialog preview=a.showLimitedAuditDialog();
    assertTrue(preview.isShowing());
    old.set(preview);
    staleShare.set(preview.getButton(DialogInterface.BUTTON_POSITIVE));
    assertNotNull(staleShare.get());
   });
   scene.moveToState(Lifecycle.State.STARTED);
   scene.moveToState(Lifecycle.State.RESUMED);
   scene.onActivity(a->{
    assertFalse(old.get().isShowing());
    AlertDialog fresh=a.showLimitedAuditDialog();
    assertNotSame(old.get(),fresh);
    assertTrue(fresh.isShowing());
    assertTrue(staleShare.get().performClick());
    assertTrue(fresh.getButton(DialogInterface.BUTTON_NEGATIVE).performClick());
   });
   inst.waitForIdleSync();
   assertEquals(0,chooser.getHits());
  } finally {
   inst.removeMonitor(chooser);
  }
 }
}
