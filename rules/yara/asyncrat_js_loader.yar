rule AsyncRAT_JS_Loader_Indicators
{
    meta:
        description = "Detects JavaScript, JScript or HTA loader chains that fetch and execute a remote payload, including AsyncRAT delivery scripts."
        author = "AsyncRAT Detection Pack"
        date = "2026-12-06"
        modified = "2026-12-06"
        reference = "https://attack.mitre.org/techniques/T1059/007/"
        status = "experimental"
        confidence = "medium"
        license = "MIT"
        tuning = "Requires a script-host plus remote-fetch primitive, not generic ActiveX/eval strings. Host goodware scan found 30 generic-engine false positives before this gate was added."

    strings:
        $name    = "AsyncRAT" ascii wide nocase
        $shell   = "WScript.Shell" ascii wide nocase
        $http1   = "MSXML2.XMLHTTP" ascii wide nocase
        $http2   = "Microsoft.XMLHTTP" ascii wide nocase
        $http3   = "WinHttp.WinHttpRequest" ascii wide nocase
        $stream  = "ADODB.Stream" ascii wide nocase
        $b64     = "FromBase64String" ascii wide nocase
        $run     = ".Run(" ascii wide nocase
        $exec    = ".Exec(" ascii wide nocase

    condition:
        filesize < 1MB and
        (
            ( $name and $shell and 1 of ($http*) )
            or
            ( $shell and 1 of ($http*) and $stream and $b64 )
            or
            ( $shell and 1 of ($http*) and 1 of ($run, $exec) and $b64 )
        )
}
