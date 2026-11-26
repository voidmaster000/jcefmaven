#!/bin/bash
set -e

if [ ! $# -eq 2 ]
  then
    echo "Usage: ./generate_maven_builds.sh <build_meta_url> <mvn_version>"
    echo ""
    echo "build_meta_url: The url to download build_meta.json from"
    echo "mvn_version: The maven version to export to"
    exit 1
fi

#CD to dir of this script
cd "$( dirname "$0" )"

#Set build info
. set_build_info.sh $1 $2

#Clear export dir
rm -rf /jcefout/*

echo "Creating maven artifacts for $mvn_version - $release_tag..."

# NOTE (Navix fork): JOGL/gluegen are not regenerated. The jcef-api pom depends on the
# upstream JogAmp repackaging already published on Maven Central (me.friwi:jogl-all:v2.4.0,
# me.friwi:gluegen-rt:v2.4.0), which is the exact JOGL version bundled by JCEF. The Windows
# JOGL *natives* are extracted from the JCEF distribution by the publishing script instead.

#API
echo "###########################################"
echo "# Creating JCEF API for all platforms     #"
echo "###########################################"
./generate_jcef_api.sh

#jcefmaven
echo "###########################################"
echo "# Creating jcefmaven for all platforms    #"
echo "###########################################"
./generate_jcefmaven.sh

#Windows amd64 (the only platform built by this fork so far)
echo "###########################################"
echo "# Creating native build for windows-amd64 #"
echo "###########################################"
./generate_natives.sh win64 windows-amd64 $release_tag $download_url_windows_amd64

#Done
echo "Done generating artifacts for $mvn_version"
