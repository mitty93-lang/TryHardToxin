package com.synthicsoft.tryhardtoxin;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import android.app.admin.DevicePolicyManager;
import android.content.Context;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;
@RunWith(AndroidJUnit4.class)
public class SmokeTest {
 @Test public void launch(){try(ActivityScenario<MainActivity> scenario=ActivityScenario.launch(MainActivity.class)){scenario.onActivity(a->assertNotNull(a.getWindow().getDecorView()));}}
 @Test public void personalModeDoesNotAcquireOwner(){Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();DevicePolicyManager d=c.getSystemService(DevicePolicyManager.class);assertNotNull(d);assertFalse(d.isDeviceOwnerApp(c.getPackageName()));assertTrue(Guardian.cycle(c).contains("PERSONAL_DEVICE"));assertFalse(d.isDeviceOwnerApp(c.getPackageName()));}
}
