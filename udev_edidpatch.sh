#!/bin/bash

# udev rule: SUBSYSTEM=="drm", ACTION=="change", ENV{HOTPLUG}=="1", RUN+="/path/to/this.sh"
#
# also requires edid-json-tools with patch_edid to be installed

# patch_edid fails otherwise (can't find edid2json)
export PATH="$PATH:/usr/local/bin/"

if [[ "$HOTPLUG" -ne 1 ]]; then
    exit 1
fi

# checks edid, a bit annoying, but return 0 if it should be patched
should_patch() {
    if ! grep "Pimax P2" $1 >> /dev/null; then
        return 1
    fi
    
    # This is not a great way to check if a patch was already applied, but it should at least work
    # I don't know a better way to do it at the moment unfortunately, but it's required, as otherwise,
    # patch_edid triggering a hotplug event would cause an endless loop (and I'm not sure if this
    # script would necessarily still be running at that time, which would make lock files an option)
    #
    # grep didn't work reliably with binary data, so the hexdump is needed for that
    if grep "75 5c 12 ca 02 07" <<< $(od -An -w1024 -t x1 -v "$1") >> /dev/null; then
        return 1
    fi
}

FULLDEVPATH="/sys/$DEVPATH/"
for CONN in "${FULLDEVPATH}card"*; do
    if [[ "$CONNECTOR" = $(cat "$CONN/connector_id") ]]; then

        FCNAME=${CONN:${#FULLDEVPATH}}
        CONNNAME=${FCNAME#"card"*"-"}
        CARDIDX=${FCNAME%"-$CONNNAME"}
        CARDIDX=${CARDIDX#"card"}

        # the connected status only gets updated after the script already ran, so it's effective inverted.
        # this means on the second invocation (after the edid overide) resets the override again, which isn't
        # really ideal, but seems to work fine. This also avoids patch_edid being called twice however.
        #
        # If it causes issues, comment out this block.
        # This will no longer reset the override, but that's only an issue if the connector is reused.
        if [ $(cat "$CONN/status") = "connected" ]; then
            echo -n "reset" > /sys/kernel/debug/dri/$CARDIDX/$CONNNAME/edid_override
            echo "reset override"
            exit
        fi

        if ! should_patch $CONN/edid ; then
            echo "Not patching"
            exit
        fi

        echo "Patching EDID for Card $CARDIDX Connector $CONNNAME"
        patch_edid override -md $CARDIDX $CONNNAME

        exit
    fi
done
