/*
===========================================================================

Return to Castle Wolfenstein single player GPL Source Code
Copyright (C) 1999-2010 id Software LLC, a ZeniMax Media company.

This file is part of the Return to Castle Wolfenstein single player GPL Source Code (RTCW SP Source Code).

RTCW SP Source Code is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

RTCW SP Source Code is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with RTCW SP Source Code.  If not, see <http://www.gnu.org/licenses/>.

In addition, the RTCW SP Source Code is also subject to certain additional terms. You should have received a copy of these additional terms immediately following the terms and conditions of the GNU General Public License which accompanied the RTCW SP Source Code.  If not, please request a copy in writing from id Software at the address below.

If you have questions concerning this license or the applicable additional terms, you may contact in writing id Software LLC, c/o ZeniMax Media Inc., Suite 120, Rockville, Maryland 20850 USA.

===========================================================================
*/

#include <float.h>

#include "../client/snd_local.h"
#include "win_local.h"
#include <stdint.h>

HRESULT ( WINAPI * pDirectSoundCreate )( GUID FAR *lpGUID, LPDIRECTSOUND FAR *lplpDS, IUnknown FAR *pUnkOuter );
#define iDirectSoundCreate( a,b,c )   pDirectSoundCreate( a,b,c )

#define SECONDARY_BUFFER_SIZE   0x10000


static qboolean dsound_init;
static int sample16;
static DWORD gSndBufSize;
static DWORD locksize;
static LPDIRECTSOUND pDS;
static LPDIRECTSOUNDBUFFER pDSBuf, pDSPBuf;
static HINSTANCE hInstDS;
#include "e0331_pcm.inc"


static const char *DSoundError( int error ) {
	switch ( error ) {
	case DSERR_BUFFERLOST:
		return "DSERR_BUFFERLOST";
	case DSERR_INVALIDCALL:
		return "DSERR_INVALIDCALLS";
	case DSERR_INVALIDPARAM:
		return "DSERR_INVALIDPARAM";
	case DSERR_PRIOLEVELNEEDED:
		return "DSERR_PRIOLEVELNEEDED";
	}

	return "unknown";
}

/* Never turn a failed query into a driver state or a sample cursor.
 * Report the first failure, powers of two and actual recovery per call. */
enum { C1DS_STATUS, C1DS_POSITION, C1DS_RESTORE, C1DS_PLAY, C1DS_LOCK, C1DS_UNLOCK, C1DS_STOP, C1DS_TOTAL };
static qboolean c1dsPaused;
static struct { HRESULT reason; unsigned errors; } c1dsResult[C1DS_TOTAL];

static qboolean DS_Accept( unsigned op, HRESULT result ) {
    static const char *const names[C1DS_TOTAL] = {
        "GetStatus", "GetCurrentPosition", "Restore", "Play", "Lock", "Unlock", "Stop"
    };
    unsigned n = c1dsResult[op].errors;
    if ( result == DS_OK ) {
        if ( n ) Com_Printf( "[DirectSound] %s recovered after %u failures\n", names[op], n );
        c1dsResult[op].errors = 0;
        return qtrue;
    }
    if ( result != c1dsResult[op].reason ) n = 0;
    c1dsResult[op].reason = result;
    c1dsResult[op].errors = ++n;
    if ( !( n & ( n - 1 ) ) ) {
        Com_Printf( "[DirectSound] %s failed hr=0x%08lx (%s) count=%u\n",
                    names[op], (unsigned long)result, DSoundError( result ), n );
    }
    return qfalse;
}

/* A stopped or lost buffer cannot supply a playback clock. Restore the
 * actual buffer, then use a fresh status to decide whether to restart. */
static qboolean DS_PlayReady( void ) {
    DWORD status;
    HRESULT result;
    if ( !pDSBuf ) return qfalse;
    result = pDSBuf->lpVtbl->GetStatus( pDSBuf, &status );
    if ( !DS_Accept( C1DS_STATUS, result ) ) {
        if ( result != DSERR_BUFFERLOST ) return qfalse;
    }
    if ( result == DSERR_BUFFERLOST || ( status & DSBSTATUS_BUFFERLOST ) ) {
        if ( !DS_Accept( C1DS_RESTORE, pDSBuf->lpVtbl->Restore( pDSBuf ) ) ) return qfalse;
        result = pDSBuf->lpVtbl->GetStatus( pDSBuf, &status );
        if ( !DS_Accept( C1DS_STATUS, result ) || ( status & DSBSTATUS_BUFFERLOST ) )
            return qfalse;
    }
    /* A map teardown may still need to lock and clear a stopped ring. */
    if ( !c1dsPaused && !( status & DSBSTATUS_PLAYING ) )
        return DS_Accept( C1DS_PLAY, pDSBuf->lpVtbl->Play( pDSBuf, 0, 0, DSBPLAY_LOOPING ) );
    return qtrue;
}

/*
==================
SNDDMA_Shutdown
==================
*/
void SNDDMA_Shutdown( void ) {
    c1dsPaused = qfalse;
	if (e0331Sink) { E0331PcmShutdown(); return; }
	Com_DPrintf( "Shutting down sound system\n" );

	if ( pDS ) {
		Com_DPrintf( "Destroying DS buffers\n" );
		if ( pDS ) {
			Com_DPrintf( "...setting NORMAL coop level\n" );
			pDS->lpVtbl->SetCooperativeLevel( pDS, g_wv.hWnd, DSSCL_PRIORITY );
		}

		if ( pDSBuf ) {
			Com_DPrintf( "...stopping and releasing sound buffer\n" );
			pDSBuf->lpVtbl->Stop( pDSBuf );
			pDSBuf->lpVtbl->Release( pDSBuf );
		}

		// only release primary buffer if it's not also the mixing buffer we just released
		if ( pDSPBuf && ( pDSBuf != pDSPBuf ) ) {
			Com_DPrintf( "...releasing primary buffer\n" );
			pDSPBuf->lpVtbl->Release( pDSPBuf );
		}
		pDSBuf = NULL;
		pDSPBuf = NULL;

		dma.buffer = NULL;

		Com_DPrintf( "...releasing DS object\n" );
		pDS->lpVtbl->Release( pDS );
	}

	if ( hInstDS ) {
		Com_DPrintf( "...freeing DSOUND.DLL\n" );
		FreeLibrary( hInstDS );
		hInstDS = NULL;
	}

	pDS = NULL;
	pDSBuf = NULL;
	pDSPBuf = NULL;
	dsound_init = qfalse;
	memset( (void *)&dma, 0, sizeof( dma ) );
	CoUninitialize();
}

/* Stop preserves both the queued samples and the hardware play cursor.
 * The first normal cursor read after release restarts the ring, including
 * the usual lost-buffer recovery. A failed Stop is retried next frame. */
void SNDDMA_Pause( qboolean paused ) {
    if ( c1dsPaused == paused && !( paused && c1dsResult[C1DS_STOP].errors ) ) return;
    c1dsPaused = paused;
    if ( e0331Sink ) {
        LARGE_INTEGER now;
        if ( !paused && QueryPerformanceCounter( &now ) && now.QuadPart >= 0 )
            e0331Qpc = (uint64_t)now.QuadPart;
        return;
    }
    if ( paused && dsound_init && pDSBuf )
        DS_Accept( C1DS_STOP, pDSBuf->lpVtbl->Stop( pDSBuf ) );
}

/*
==================
SNDDMA_Init

Initialize direct sound
Returns false if failed
==================
*/
qboolean SNDDMA_Init( void ) {
	if (Cvar_VariableIntegerValue("s_e0331Pcm") == 1) return E0331PcmInit();

	memset( (void *)&dma, 0, sizeof( dma ) );
	dsound_init = 0;
	memset( c1dsResult, 0, sizeof( c1dsResult ) );

	{
		HRESULT hr = CoInitialize( NULL );
		if ( FAILED( hr ) )
			Com_Printf( "DirectSound init: CoInitialize=0x%08lx\n", (unsigned long)hr );
	}

	if ( !SNDDMA_InitDS() ) {
		return qfalse;
	}

	dsound_init = qtrue;

	Com_DPrintf( "Completed successfully\n" );

	return qtrue;
}

#undef DEFINE_GUID

#define DEFINE_GUID( name, l, w1, w2, b1, b2, b3, b4, b5, b6, b7, b8 ) \
	EXTERN_C const GUID name \
	= { l, w1, w2, { b1, b2,  b3,  b4,  b5,  b6,  b7,  b8 } }

// DirectSound Component GUID {47D4D946-62E8-11CF-93BC-444553540000}
DEFINE_GUID( CLSID_DirectSound, 0x47d4d946, 0x62e8, 0x11cf, 0x93, 0xbc, 0x44, 0x45, 0x53, 0x54, 0x0, 0x0 );

// DirectSound 8.0 Component GUID {3901CC3F-84B5-4FA4-BA35-AA8172B8A09B}
DEFINE_GUID( CLSID_DirectSound8, 0x3901cc3f, 0x84b5, 0x4fa4, 0xba, 0x35, 0xaa, 0x81, 0x72, 0xb8, 0xa0, 0x9b );

DEFINE_GUID( IID_IDirectSound8, 0xC50A7E93, 0xF395, 0x4834, 0x9E, 0xF6, 0x7F, 0xA9, 0x9D, 0xE5, 0x09, 0x66 );
DEFINE_GUID( IID_IDirectSound, 0x279AFA83, 0x4981, 0x11CE, 0xA5, 0x21, 0x00, 0x20, 0xAF, 0x0B, 0xE5, 0x60 );


int SNDDMA_InitDS() {
	HRESULT hresult, first;
	DSBUFFERDESC dsbuf;
	DSBCAPS dsbcaps;
	WAVEFORMATEX format;
	int use8;

	Com_Printf( "Initializing DirectSound\n" );

	use8 = 1;
	// Create IDirectSound using the primary sound device
	if ( FAILED( hresult = CoCreateInstance( &CLSID_DirectSound8, NULL, CLSCTX_INPROC_SERVER, &IID_IDirectSound8, (void **)&pDS ) ) ) {
		first = hresult;
		use8 = 0;
		if ( FAILED( hresult = CoCreateInstance( &CLSID_DirectSound, NULL, CLSCTX_INPROC_SERVER, &IID_IDirectSound, (void **)&pDS ) ) ) {
			Com_Printf( "DirectSound init: CoCreateInstance8=0x%08lx CoCreateInstance=0x%08lx\n",
						(unsigned long)first, (unsigned long)hresult );
			SNDDMA_Shutdown();
			return qfalse;
		}
	}

	hresult = pDS->lpVtbl->Initialize( pDS, NULL );
	if ( FAILED( hresult ) ) {
		/* Preserve the existing cooperative-level attempt. */
		Com_Printf( "DirectSound init: Initialize=0x%08lx\n", (unsigned long)hresult );
	} else {
		Com_DPrintf( "ok\n" );
	}

	Com_DPrintf( "...setting DSSCL_PRIORITY coop level: " );

	hresult = pDS->lpVtbl->SetCooperativeLevel( pDS, g_wv.hWnd, DSSCL_PRIORITY );
	if ( DS_OK != hresult ) {
		Com_Printf( "DirectSound init: SetCooperativeLevel=0x%08lx\n", (unsigned long)hresult );
		SNDDMA_Shutdown();
		return qfalse;
	}
	Com_DPrintf( "ok\n" );


	// create the secondary buffer we'll actually work with
	dma.channels = 2;
	dma.samplebits = 16;

	if ( s_khz->integer == 44 ) {
		dma.speed = 44100;
	} else if ( s_khz->integer == 22 ) {
		dma.speed = 22050;
	} else {
		dma.speed = 11025;
	}

	memset( &format, 0, sizeof( format ) );
	format.wFormatTag = WAVE_FORMAT_PCM;
	format.nChannels = dma.channels;
	format.wBitsPerSample = dma.samplebits;
	format.nSamplesPerSec = dma.speed;
	format.nBlockAlign = format.nChannels * format.wBitsPerSample / 8;
	format.cbSize = 0;
	format.nAvgBytesPerSec = format.nSamplesPerSec * format.nBlockAlign;

	memset( &dsbuf, 0, sizeof( dsbuf ) );
	dsbuf.dwSize = sizeof( DSBUFFERDESC );

	// Micah: take advantage of 2D hardware.if available.
	dsbuf.dwFlags = DSBCAPS_LOCHARDWARE;
	if ( use8 ) {
		dsbuf.dwFlags |= DSBCAPS_GETCURRENTPOSITION2;
	}
	dsbuf.dwBufferBytes = SECONDARY_BUFFER_SIZE;
	dsbuf.lpwfxFormat = &format;

	memset( &dsbcaps, 0, sizeof( dsbcaps ) );
	dsbcaps.dwSize = sizeof( dsbcaps );

	Com_DPrintf( "...creating secondary buffer: " );
	first = pDS->lpVtbl->CreateSoundBuffer( pDS, &dsbuf, &pDSBuf, NULL );
	if ( DS_OK == first ) {
		Com_Printf( "locked hardware.  ok\n" );
	} else {
		// Couldn't get hardware, fallback to software.
		dsbuf.dwFlags = DSBCAPS_LOCSOFTWARE;
		if ( use8 ) {
			dsbuf.dwFlags |= DSBCAPS_GETCURRENTPOSITION2;
		}
		hresult = pDS->lpVtbl->CreateSoundBuffer( pDS, &dsbuf, &pDSBuf, NULL );
		if ( DS_OK != hresult ) {
			Com_Printf( "DirectSound init: CreateSoundBuffer(hardware)=0x%08lx CreateSoundBuffer(software)=0x%08lx\n",
						(unsigned long)first, (unsigned long)hresult );
			SNDDMA_Shutdown();
			return qfalse;
		}
		Com_DPrintf( "forced to software.  ok\n" );
	}

	// Make sure mixer is active
	hresult = pDSBuf->lpVtbl->Play( pDSBuf, 0, 0, DSBPLAY_LOOPING );
	if ( DS_OK != hresult ) {
		Com_Printf( "DirectSound init: Play=0x%08lx\n", (unsigned long)hresult );
		SNDDMA_Shutdown();
		return qfalse;
	}

	// get the returned buffer size
	hresult = pDSBuf->lpVtbl->GetCaps( pDSBuf, &dsbcaps );
	if ( DS_OK != hresult ) {
		Com_Printf( "DirectSound init: GetCaps=0x%08lx\n", (unsigned long)hresult );
		SNDDMA_Shutdown();
		return qfalse;
	}

	gSndBufSize = dsbcaps.dwBufferBytes;

	dma.channels = format.nChannels;
	dma.samplebits = format.wBitsPerSample;
	dma.speed = format.nSamplesPerSec;
	dma.samples = gSndBufSize / ( dma.samplebits / 8 );
	dma.submission_chunk = 1;
	dma.buffer = NULL;          // must be locked first

	sample16 = ( dma.samplebits / 8 ) - 1;

	SNDDMA_BeginPainting();
	if ( dma.buffer ) {
		memset( dma.buffer, 0, dma.samples * dma.samplebits / 8 );
	}
	SNDDMA_Submit();
	return 1;
}
/*
==============
SNDDMA_GetDMAPos

return the current sample position (in mono samples read)
inside the recirculating dma buffer, so the mixing code will know
how many sample are required to fill it up.
===============
*/
int SNDDMA_GetDMAPos( void ) {
    DWORD play, write;
    HRESULT result;
    if ( c1dsPaused ) return -1;
    if ( e0331Sink ) return E0331PcmCursor();
    if ( !dsound_init || !DS_PlayReady() ) return -1;
    result = pDSBuf->lpVtbl->GetCurrentPosition( pDSBuf, &play, &write );
    if ( !DS_Accept( C1DS_POSITION, result ) ) return -1;
    return (int)( ( play >> sample16 ) & ( dma.samples - 1 ) );
}

/*
==============
SNDDMA_BeginPainting

Makes sure dma.buffer is valid
===============
*/
void SNDDMA_BeginPainting( void ) {
    int reps = 0;
    DWORD dwSize2;
    LPVOID pbuf, pbuf2;
    HRESULT hresult;
    if ( e0331Sink ) { E0331PcmBegin(); return; }
    dma.buffer = NULL;
    if ( !DS_PlayReady() ) return;
    for ( ;; ) {
        hresult = pDSBuf->lpVtbl->Lock( pDSBuf, 0, gSndBufSize, &pbuf, &locksize,
                                       &pbuf2, &dwSize2, 0 );
        if ( DS_Accept( C1DS_LOCK, hresult ) ) break;
        if ( hresult != DSERR_BUFFERLOST ) {
            S_Shutdown();
            return;
        }
        if ( !DS_Accept( C1DS_RESTORE, pDSBuf->lpVtbl->Restore( pDSBuf ) ) ||
             ++reps > 2 || !DS_PlayReady() ) return;
    }
    dma.buffer = (unsigned char *)pbuf;
}

/*
==============
SNDDMA_Submit

Send sound to device if buffer isn't really the dma buffer
Also unlocks the dsound buffer
===============
*/
void SNDDMA_Submit( void ) {
    if ( e0331Sink ) { E0331PcmSubmit(); return; }
    if ( pDSBuf && dma.buffer ) {
        HRESULT hr = pDSBuf->lpVtbl->Unlock( pDSBuf, dma.buffer, locksize, NULL, 0 );
        dma.buffer = NULL;
        DS_Accept( C1DS_UNLOCK, hr );
    }
}


/*
=================
SNDDMA_Activate

When we change windows we need to do this
=================
*/
void SNDDMA_Activate( void ) {
	if (e0331Sink) return;
	if ( !pDS ) {
		return;
	}

	if ( DS_OK != pDS->lpVtbl->SetCooperativeLevel( pDS, g_wv.hWnd, DSSCL_PRIORITY ) ) {
		Com_Printf( "sound SetCooperativeLevel failed\n" );
		SNDDMA_Shutdown();
	}
}
