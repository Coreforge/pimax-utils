#include <iostream>
#include <sstream>
#include <json/json.h>
#include <fstream>
#include <cmath>

// because of non-blocking io
#include <unistd.h>

//pvr sdk header files.
#include "PVR_API.h"

#define IPD_INTERVAL 0.002

pvrEnvHandle m_pvrEnv;
pvrSessionHandle m_pvrSession;

char rdbuf[128];


float getIPD(){
	pvrEyeRenderInfo eyeRenderInfo[pvrEye_Count];
	pvr_getEyeRenderInfo(m_pvrSession, pvrEye_Left, &eyeRenderInfo[pvrEye_Left]);
	pvr_getEyeRenderInfo(m_pvrSession, pvrEye_Right, &eyeRenderInfo[pvrEye_Right]);
	pvrPosef hmdToEyePose[2];
	hmdToEyePose[0] = eyeRenderInfo[0].HmdToEyePose;
	hmdToEyePose[1] = eyeRenderInfo[1].HmdToEyePose;
	return hmdToEyePose[1].Position.x * 2.f;
}

void dumpMesh(Json::Value& mainVal){
    pvrVector2f in;
	pvrVector2f out[3];
	int ui = 0;
	int vi = 0;
    pvrEyeRenderInfo eyeRenderInfo[pvrEye_Count];
	pvr_getEyeRenderInfo(m_pvrSession, pvrEye_Left, &eyeRenderInfo[pvrEye_Left]);
	pvr_getEyeRenderInfo(m_pvrSession, pvrEye_Right, &eyeRenderInfo[pvrEye_Right]);
	pvrPosef hmdToEyePose[2];
	hmdToEyePose[0] = eyeRenderInfo[0].HmdToEyePose;
	hmdToEyePose[1] = eyeRenderInfo[1].HmdToEyePose;
    Json::Value meshvalue;
	for (int eye = 0; eye < 2; eye++) {
        Json::Value viewValueMain;

        Json::Value FOV;
        FOV.append(eyeRenderInfo[eye].Fov.UpTan);
        FOV.append(eyeRenderInfo[eye].Fov.DownTan);
        FOV.append(eyeRenderInfo[eye].Fov.LeftTan);
        FOV.append(eyeRenderInfo[eye].Fov.RightTan);
        viewValueMain["fovtan"] = FOV;
		Json::Value viewValuePoints;
		viewValuePoints.resize(65 * 65 * 12);
		size_t val_idx = 0;
		float mul = eye ? 1.f : -1.f;
		for (vi = 0; vi < 65; vi++) {
			for (ui = 0; ui < 65; ui++) {
				float u = ((float)ui / 64.f);
				float v = ((float)vi / 64.f);
				float angle = 90 * (3.1415926535f / 180.f) * mul;
				in.x = u;
				in.y = v;
				pvr_getHmdDistortedUV(m_pvrSession, (pvrEyeType)eye, in, out);
				//std::stringstream s2;
				//s2 << "[" << eye << "] " << in.x << ":" << in.y << " -> " << out[0].x << ":" << out[0].y << " " << out[1].x << ":" << out[1].y << " " << out[2].x << ":" << out[2].y << " " << std::endl;
				//std::string s = s2.str();
				//pvr_logMessage(m_pvrEnv, pvrInfo, s.c_str());


				viewValuePoints[Json::Value::ArrayIndex(val_idx++)] = Json::Value(in.x);
				viewValuePoints[Json::Value::ArrayIndex(val_idx++)] = Json::Value(in.y);
				pvrVector2f rot = out[0];//convertRotate(out[0], angle);
				viewValuePoints[Json::Value::ArrayIndex(val_idx++)] = Json::Value(out[0].x);
				viewValuePoints[Json::Value::ArrayIndex(val_idx++)] = Json::Value(out[0].y);
				rot = out[1];//convertRotate(out[1], angle);
				viewValuePoints[Json::Value::ArrayIndex(val_idx++)] = Json::Value(out[1].x);
				viewValuePoints[Json::Value::ArrayIndex(val_idx++)] = Json::Value(out[1].y);
				rot = out[2];//convertRotate(out[2], angle);
				viewValuePoints[Json::Value::ArrayIndex(val_idx++)] = Json::Value(out[2].x);
				viewValuePoints[Json::Value::ArrayIndex(val_idx++)] = Json::Value(out[2].y);
				viewValuePoints[Json::Value::ArrayIndex(val_idx++)] = 0.0f;
				viewValuePoints[Json::Value::ArrayIndex(val_idx++)] = 0.0f;
				viewValuePoints[Json::Value::ArrayIndex(val_idx++)] = 0.0f;
				viewValuePoints[Json::Value::ArrayIndex(val_idx++)] = 0.0f;
			}
		}
        viewValueMain["points"] = viewValuePoints;
		meshvalue.append(viewValueMain);
	}
    mainVal[std::to_string(hmdToEyePose[1].Position.x * 2.f)] = meshvalue;
}

int main(){
    int ret;
    ret = pvr_initialise(&m_pvrEnv);
    if(ret != pvr_success){
        std::cerr << "pvr_initialize failed!" << std::endl;
        return 1;
    }
    ret = pvr_createSession(m_pvrEnv, &m_pvrSession);
    if(ret != pvr_success){
        std::cerr << "pvr_createSession failed!" << std::endl;
        return 1;
    }

    pvrEyeRenderInfo eyeRenderInfo[pvrEye_Count];
	pvr_getEyeRenderInfo(m_pvrSession, pvrEye_Left, &eyeRenderInfo[pvrEye_Left]);
	pvr_getEyeRenderInfo(m_pvrSession, pvrEye_Right, &eyeRenderInfo[pvrEye_Right]);
	pvrPosef hmdToEyePose[2];
	hmdToEyePose[0] = eyeRenderInfo[0].HmdToEyePose;
	hmdToEyePose[1] = eyeRenderInfo[1].HmdToEyePose;

	// dump Eye pose data
	std::stringstream ss;
	ss << "Eye position: " << hmdToEyePose[0].Position.x << " " << hmdToEyePose[0].Position.y << " " << hmdToEyePose[0].Position.z << " Orientation: "
		<< hmdToEyePose[0].Orientation.x << " " << hmdToEyePose[0].Orientation.y << " " << hmdToEyePose[0].Orientation.z << " " << hmdToEyePose[0].Orientation.w
		<< std::endl;
	ss << "FOV 0: " << eyeRenderInfo[0].Fov.UpTan << " " << eyeRenderInfo[0].Fov.DownTan << " " << eyeRenderInfo[0].Fov.LeftTan << " " << eyeRenderInfo[0].Fov.RightTan << std::endl;
	ss << "FOV 1: " << eyeRenderInfo[1].Fov.UpTan << " " << eyeRenderInfo[1].Fov.DownTan << " " << eyeRenderInfo[1].Fov.LeftTan << " " << eyeRenderInfo[1].Fov.RightTan << std::endl;
	ss << "Distorted Viewport 0: " << eyeRenderInfo[0].DistortedViewport.Pos.x << " " << eyeRenderInfo[0].DistortedViewport.Pos.y << " "
		<< eyeRenderInfo[0].DistortedViewport.Size.w << " " << eyeRenderInfo[0].DistortedViewport.Size.h << std::endl;
	ss << "Distorted Viewport 1: " << eyeRenderInfo[1].DistortedViewport.Pos.x << " " << eyeRenderInfo[1].DistortedViewport.Pos.y << " "
		<< eyeRenderInfo[1].DistortedViewport.Size.w << " " << eyeRenderInfo[1].DistortedViewport.Size.h << std::endl;
	ss << "PixelsPerTanAngleAtCenter 0: " << eyeRenderInfo[0].PixelsPerTanAngleAtCenter.x << " " << eyeRenderInfo[0].PixelsPerTanAngleAtCenter.y << std::endl;
	ss << "PixelsPerTanAngleAtCenter 1: " << eyeRenderInfo[1].PixelsPerTanAngleAtCenter.x << " " << eyeRenderInfo[1].PixelsPerTanAngleAtCenter.y << std::endl;
	auto str = ss.str();
	pvr_logMessage(m_pvrEnv, pvrInfo, str.c_str());
	std::cout << ss.str();

    /*in.x = 1;
	in.y = 1;
	pvr_getHmdDistortedUV(m_pvrSession, pvrEye_Left, in, out);	// left eye*/
    Json::Value mainVal;
    Json::Value dumpVal;
	bool run = true;
	float lastIPD = 0;
	std::cin.rdbuf()->pubsetbuf(0,0);
	while(run){
		if(fabs(lastIPD - getIPD()) > IPD_INTERVAL){
			std::cout << "Getting mesh for IPD " << getIPD();
			std::cout.flush();
    		dumpMesh(mainVal);
    		std::ofstream dumpfile("meshDump.json");
			dumpfile << mainVal;
			dumpfile.close();
			lastIPD = getIPD();
			std::cout << " done." << std::endl;
		}	
		/*std::cin.seekg(0, std::cin.end);
		int length = std::cin.tellg();
		std::cout << length;
    	if(length != -1 && length){
			std::cin.seekg(0);
			std::vector<char> data(length);
			std::cin.read(data.data(), length);
			std::cout << "Dump requested!" << std::endl;
    	}*/
	}

    return 0;
}