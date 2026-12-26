package com.moussadg.digitext;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(DtFilesPlugin.class);
        super.onCreate(savedInstanceState);
        // barres du téléphone masquées pendant l'image de chargement
        androidx.core.view.WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView())
            .hide(androidx.core.view.WindowInsetsCompat.Type.statusBars());
    }
}
