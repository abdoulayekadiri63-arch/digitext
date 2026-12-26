package com.moussadg.digitext;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.database.Cursor;
import android.net.Uri;
import android.print.PrintAttributes;
import android.print.PrintManager;
import android.provider.DocumentsContract;
import android.provider.OpenableColumns;
import android.util.Base64;
import androidx.activity.result.ActivityResult;
import com.getcapacitor.*;
import com.getcapacitor.annotation.*;
import java.io.*;

@CapacitorPlugin(name = "DtFiles")
public class DtFilesPlugin extends Plugin {
    @PluginMethod
    public void create(PluginCall call) {
        Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE);
        i.setType(call.getString("mime", "application/octet-stream"));
        i.putExtra(Intent.EXTRA_TITLE, call.getString("name", "document.docx"));
        startActivityForResult(call, i, "picked");
    }

    @PluginMethod
    public void open(PluginCall call) {
        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE);
        i.setType("*/*");
        startActivityForResult(call, i, "picked");
    }

    @PluginMethod
    public void pending(PluginCall call) {
        Intent i = getActivity().getIntent();
        JSObject o = new JSObject();
        if (i != null && i.getData() != null && (Intent.ACTION_VIEW.equals(i.getAction()) || Intent.ACTION_EDIT.equals(i.getAction()))) {
            Uri uri = i.getData();
            o = stat(uri);
            o.put("uri", uri.toString());
            i.setAction(Intent.ACTION_MAIN); // traité une seule fois
        }
        call.resolve(o);
    }

    @Override
    protected void handleOnNewIntent(Intent intent) {
        super.handleOnNewIntent(intent);
        getActivity().setIntent(intent);
    }

    @ActivityCallback
    private void picked(PluginCall call, ActivityResult result) {
        if (call == null) return;
        Intent data = result.getData();
        if (result.getResultCode() != Activity.RESULT_OK || data == null || data.getData() == null) {
            call.reject("Annulé", "CANCELLED");
            return;
        }
        Uri uri = data.getData();
        int flags = data.getFlags() & (Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_WRITE_URI_PERMISSION);
        try {
            getContext().getContentResolver().takePersistableUriPermission(uri, flags);
        } catch (SecurityException ignored) { /* le fournisseur n'offre pas d'accès durable */ }
        JSObject o = stat(uri);
        o.put("uri", uri.toString());
        call.resolve(o);
    }

    private JSObject stat(Uri uri) {
        JSObject o = new JSObject();
        o.put("name", "document");
        o.put("modified", 0);
        try (Cursor c = getContext().getContentResolver().query(uri, null, null, null, null)) {
            if (c != null && c.moveToFirst()) {
                int n = c.getColumnIndex(OpenableColumns.DISPLAY_NAME);
                int m = c.getColumnIndex(DocumentsContract.Document.COLUMN_LAST_MODIFIED);
                if (n >= 0) o.put("name", c.getString(n));
                if (m >= 0) o.put("modified", c.getLong(m));
            }
        }
        return o;
    }

    private byte[] readAll(Uri uri) throws IOException {
        try (InputStream in = getContext().getContentResolver().openInputStream(uri)) {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[65536];
            for (int n; (n = in.read(buf)) > 0; ) out.write(buf, 0, n);
            return out.toByteArray();
        }
    }

    private void put(Uri uri, byte[] bytes) throws IOException {
        try (OutputStream out = getContext().getContentResolver().openOutputStream(uri, "wt")) {
            out.write(bytes);
        }
    }

    private void fail(PluginCall call, Exception e) {
        boolean gone = e instanceof FileNotFoundException || e instanceof SecurityException;
        call.reject(e.getMessage(), gone ? "NOT_FOUND" : "IO");
    }

    @PluginMethod
    public void stat(PluginCall call) {
        try {
            call.resolve(stat(Uri.parse(call.getString("uri"))));
        } catch (Exception e) { fail(call, e); }
    }

    @PluginMethod
    public void read(PluginCall call) {
        try {
            Uri uri = Uri.parse(call.getString("uri"));
            JSObject o = stat(uri);
            o.put("data", Base64.encodeToString(readAll(uri), Base64.NO_WRAP));
            call.resolve(o);
        } catch (Exception e) { fail(call, e); }
    }

    @PluginMethod
    public void write(PluginCall call) {
        try {
            Uri uri = Uri.parse(call.getString("uri"));
            byte[] next = Base64.decode(call.getString("data", ""), Base64.DEFAULT);
            byte[] old = readAll(uri);
            try {
                put(uri, next);
            } catch (Exception e) {
                put(uri, old); // restaure l'original si l'écriture échoue
                throw e;
            }
            call.resolve(stat(uri));
        } catch (Exception e) { fail(call, e); }
    }

    @PluginMethod
    public void bars(PluginCall call) {
        getActivity().runOnUiThread(() -> {
            androidx.core.view.WindowCompat.getInsetsController(getActivity().getWindow(), getActivity().getWindow().getDecorView())
                .show(androidx.core.view.WindowInsetsCompat.Type.statusBars());
            call.resolve();
        });
    }

    @PluginMethod
    public void print(PluginCall call) {
        getActivity().runOnUiThread(() -> {
            PrintManager pm = (PrintManager) getActivity().getSystemService(Context.PRINT_SERVICE);
            pm.print("DIGITEXT", getBridge().getWebView().createPrintDocumentAdapter("DIGITEXT"), new PrintAttributes.Builder().build());
            call.resolve();
        });
    }
}
